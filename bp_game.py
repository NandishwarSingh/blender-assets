"""
bp_game.py — GAME-READY fine-detail pipeline (high-poly -> low-poly normal bake).

The industry solution to "fine detail on a game model": sculpt/generate detail on
a high-poly, bake it into a tangent-space NORMAL MAP on a low-poly game mesh, ship
low-poly + maps. The engine renders the low-poly but the normal map fakes the
veins / muscle striations / pores in real time. Everything here EXPORTS to GLB
(unlike render-time displacement / DOF / particles).

    import bp_common as bp
    import bp_game as game
"""
import os
import bpy
import addon_utils
import bp_common as bp


# --------------------------------------------------------------------------- #
# Procedural high-poly detail (legacy textures drive Displace modifiers)
# --------------------------------------------------------------------------- #
def legacy_tex(name, ttype, noise_scale=0.25, **kw):
    t = bpy.data.textures.new(name, type=ttype)
    if hasattr(t, 'noise_scale'):
        t.noise_scale = noise_scale
    for k, v in kw.items():
        if hasattr(t, k):
            setattr(t, k, v)
    return t


def add_displace(obj, tex, strength=0.01, mid=0.5, coords='LOCAL'):
    m = obj.modifiers.new("disp_" + tex.name, 'DISPLACE')
    m.texture = tex
    m.strength = strength
    m.mid_level = mid
    m.texture_coords = coords
    return m


def duplicate(obj, name):
    new = obj.copy()
    new.data = obj.data.copy()
    new.name = name
    bpy.context.collection.objects.link(new)
    return new


# --------------------------------------------------------------------------- #
# The bake: high -> low tangent-space normal map
# --------------------------------------------------------------------------- #
def bake_normal(high, low, size=2048, ray=0.08, cage=0.05, margin=16, samples=4,
                out_name="baked_normal", normal_strength=1.0):
    addon_utils.enable('cycles', default_set=True, persistent=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples

    if not low.data.materials:
        low.data.materials.append(bp.material("LowMat", "#b58a6e", roughness=0.55))
    mat = low.data.materials[0]
    mat.use_nodes = True
    nt = mat.node_tree

    img = bpy.data.images.new(out_name, size, size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color'
    tnode = nt.nodes.new("ShaderNodeTexImage")
    tnode.image = img
    for n in nt.nodes:
        n.select = False
    tnode.select = True            # bake CANCELS unless target node is select+active
    nt.nodes.active = tnode

    bk = sc.render.bake
    bk.use_selected_to_active = True
    bk.cage_extrusion = cage
    bk.max_ray_distance = ray
    bk.margin = margin
    bk.use_cage = False

    bpy.ops.object.select_all(action='DESELECT')
    high.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', use_clear=True)

    path = os.path.join(bp.TEX, out_name + ".png")
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()

    # wire the baked map into the low-poly material so it renders / exports
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = normal_strength
    nt.links.new(tnode.outputs["Color"], nm.inputs["Color"])
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return path, img


def bake_normal_self(low, size=2048, margin=16, samples=4, out_name="baked_normal"):
    """Bake the low-poly's own shader bump/normal (procedural detail) into a
    tangent-space normal map. No high/low alignment -> no cage/ray artifacts.
    The detail must already be wired into the BSDF 'Normal' input."""
    addon_utils.enable('cycles', default_set=True, persistent=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    mat = low.data.materials[0]
    mat.use_nodes = True
    nt = mat.node_tree
    img = bpy.data.images.new(out_name, size, size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color'
    tnode = nt.nodes.new("ShaderNodeTexImage")
    tnode.image = img
    for n in nt.nodes:
        n.select = False
    tnode.select = True            # bake CANCELS unless target node is select+active
    nt.nodes.active = tnode
    bk = sc.render.bake
    bk.use_selected_to_active = False
    bk.margin = margin
    bpy.ops.object.select_all(action='DESELECT')
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', use_clear=True)
    path = os.path.join(bp.TEX, out_name + ".png")
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    return path, img


def apply_baked_normal(low, img):
    """Replace procedural bump with the baked normal-map image on the BSDF."""
    nt = low.data.materials[0].node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tnode = nt.nodes.new("ShaderNodeTexImage")
    tnode.image = img
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tnode.outputs["Color"], nm.inputs["Color"])
    # disconnect any existing Normal input, then connect the baked map
    for link in list(nt.links):
        if link.to_socket == bsdf.inputs["Normal"]:
            nt.links.remove(link)
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return tnode


def bake_ao(high, low, size=2048, margin=16, samples=16, out_name="baked_ao"):
    """Optional ambient-occlusion bake (crevice shadowing) -> multiply into albedo."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    mat = low.data.materials[0]
    nt = mat.node_tree
    img = bpy.data.images.new(out_name, size, size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color'
    tnode = nt.nodes.new("ShaderNodeTexImage")
    tnode.image = img
    for n in nt.nodes:
        n.select = False
    tnode.select = True            # bake CANCELS unless target node is select+active
    nt.nodes.active = tnode
    bk = sc.render.bake
    bk.use_selected_to_active = True
    bpy.ops.object.select_all(action='DESELECT')
    high.select_set(True); low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type='AO', use_clear=True)
    path = os.path.join(bp.TEX, out_name + ".png")
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    return path, img


def export_glb_game(objs, name):
    """Game-ready GLB with TANGENTS (needed by three.js for the normal map)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    path = os.path.join(bp.OUT_GLB, f"{name}.glb")
    bpy.ops.export_scene.gltf(
        filepath=path, export_format='GLB', use_selection=True,
        export_apply=True, export_yup=True, export_materials='EXPORT',
        export_tangents=True, export_normals=True,
        export_cameras=False, export_lights=False,
    )
    return path
