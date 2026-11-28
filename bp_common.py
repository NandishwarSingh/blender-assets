"""
bp_common.py — reusable Blender (bpy) harness for stylized low-poly game assets.

Targets Blender 5.1 API. Run as:
    Blender --background --python <model_script>.py
where the model script does `import bp_common as bp` (same directory).

Conventions:
  * +Z up, +Y forward (matches glTF after exporter axis conversion).
  * 1 Blender unit = 1 meter. Keep assets human/real scale for engines.
  * Materials use sRGB hex; converted to linear for correct color.
  * Game-ready: modifiers applied on export, only asset objects exported.
"""

import bpy
import bmesh
import math
import os
from mathutils import Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_GLB = os.path.join(ROOT, "out", "glb")
OUT_REND = os.path.join(ROOT, "out", "renders")
OUT_BLEND = os.path.join(ROOT, "out", "blend")
TEX = os.path.join(ROOT, "textures")
for d in (OUT_GLB, OUT_REND, OUT_BLEND, TEX):
    os.makedirs(d, exist_ok=True)

TAU = math.tau
R = math.radians


# --------------------------------------------------------------------------- #
# Scene / color
# --------------------------------------------------------------------------- #
def reset_scene():
    """Wipe everything to a clean empty scene."""
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images,
                 bpy.data.curves, bpy.data.lights, bpy.data.cameras,
                 bpy.data.node_groups):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def _srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexcol(h, a=1.0):
    """'#rrggbb' (sRGB) -> linear RGBA tuple for Blender."""
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (_srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b), a)


# --------------------------------------------------------------------------- #
# Materials (stylized — flat base color, glTF-safe Principled BSDF)
# --------------------------------------------------------------------------- #
def material(name, color, roughness=0.6, metallic=0.0,
             emission=None, emission_strength=2.5, alpha=1.0):
    """Create/return a stylized Principled material. `color` is sRGB hex."""
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hexcol(color, alpha)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        m.blend_method = 'BLEND'
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = hexcol(emission)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return m


def pbr_material(name, color_path, rough_path=None, normal_path=None,
                 metallic=0.0, tiling=1.0):
    """Build a glTF-exportable PBR material from image maps on disk."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = metallic
    texco = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (tiling, tiling, tiling)
    nt.links.new(texco.outputs["UV"], mapping.inputs["Vector"])

    def tex(path, noncolor=False):
        im = bpy.data.images.load(path, check_existing=True)
        if noncolor:
            im.colorspace_settings.name = 'Non-Color'
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = im
        nt.links.new(mapping.outputs["Vector"], n.inputs["Vector"])
        return n

    col = tex(color_path)
    nt.links.new(col.outputs["Color"], bsdf.inputs["Base Color"])
    if rough_path:
        r = tex(rough_path, noncolor=True)
        nt.links.new(r.outputs["Color"], bsdf.inputs["Roughness"])
    if normal_path:
        nrm = tex(normal_path, noncolor=True)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(nrm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def uv_smart_project(obj, angle=66, island_margin=0.02):
    sel(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=R(angle), island_margin=island_margin)
    bpy.ops.object.mode_set(mode='OBJECT')


def assign(obj, mat, face_indices=None):
    """Assign material to an object. If face_indices given, append the material
    as a new slot and assign only those faces; else set as the sole material."""
    if face_indices is None:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        return 0
    if mat.name not in [m.name for m in obj.data.materials]:
        obj.data.materials.append(mat)
    slot = [m.name for m in obj.data.materials].index(mat.name)
    for fi in face_indices:
        obj.data.polygons[fi].material_index = slot
    return slot


# --------------------------------------------------------------------------- #
# Geometry helpers
# --------------------------------------------------------------------------- #
def _link(obj):
    bpy.context.collection.objects.link(obj)
    return obj


def new_mesh_obj(name):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me)
    return _link(ob)


def bm_to_obj(bm, name, mat=None):
    """Finalize a bmesh into a linked object."""
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    _link(ob)
    if mat:
        ob.data.materials.append(mat)
    return ob


def cube(name, size=(1, 1, 1), location=(0, 0, 0), mat=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    ob = bm_to_obj(bm, name, mat)
    ob.location = location
    return ob


def cylinder(name, radius=0.5, depth=1.0, verts=16, location=(0, 0, 0),
             cap=True, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=verts,
                          radius1=radius, radius2=radius, depth=depth)
    ob = bm_to_obj(bm, name, mat)
    ob.location = location
    return ob


def cone(name, r1=0.5, r2=0.0, depth=1.0, verts=12, location=(0, 0, 0),
         cap=True, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=True, segments=verts,
                          radius1=r1, radius2=r2, depth=depth)
    ob = bm_to_obj(bm, name, mat)
    ob.location = location
    return ob


def ico(name, radius=0.5, subdiv=2, location=(0, 0, 0), mat=None):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    ob = bm_to_obj(bm, name, mat)
    ob.location = location
    return ob


def uvsphere(name, radius=0.5, u=16, v=10, location=(0, 0, 0), mat=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=radius)
    ob = bm_to_obj(bm, name, mat)
    ob.location = location
    return ob


# --------------------------------------------------------------------------- #
# Modifiers / shading
# --------------------------------------------------------------------------- #
def bevel(obj, width=0.02, segments=2, angle=R(40), clamp=True):
    m = obj.modifiers.new("Bevel", 'BEVEL')
    m.width = width
    m.segments = segments
    m.limit_method = 'ANGLE'
    m.angle_limit = angle
    m.use_clamp_overlap = clamp
    m.harden_normals = True
    return m


def subsurf(obj, levels=1, render=2):
    m = obj.modifiers.new("Subsurf", 'SUBSURF')
    m.levels = levels
    m.render_levels = render
    return m


def mirror(obj, axis='X', bisect=True):
    m = obj.modifiers.new("Mirror", 'MIRROR')
    m.use_axis = (axis == 'X', axis == 'Y', axis == 'Z')
    if bisect:
        m.use_bisect_axis = m.use_axis
    return m


def solidify(obj, thickness=0.03):
    m = obj.modifiers.new("Solidify", 'SOLIDIFY')
    m.thickness = thickness
    return m


def shade_smooth(obj, auto_angle=R(35)):
    sel(obj)
    bpy.ops.object.shade_smooth()
    try:
        bpy.ops.object.shade_auto_smooth(angle=auto_angle)
    except Exception:
        pass


def shade_flat(obj):
    sel(obj)
    bpy.ops.object.shade_flat()


# --------------------------------------------------------------------------- #
# Object utils
# --------------------------------------------------------------------------- #
def sel(obj, active=True):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    if active:
        bpy.context.view_layer.objects.active = obj


def origin_to_geometry(obj):
    sel(obj)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')


def set_origin_bottom(obj):
    """Move origin to the bottom-center of the bbox, then drop object onto Z=0."""
    sel(obj)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    # shift origin down to lowest vertex
    lowest = min((obj.matrix_world @ v.co).z for v in obj.data.vertices)
    obj.location.z -= lowest


def join(objs, name=None):
    objs = [o for o in objs if o]
    sel(objs[0])
    for o in objs[1:]:
        o.select_set(True)
    bpy.ops.object.join()
    res = bpy.context.object
    if name:
        res.name = name
        res.data.name = name
    return res


def apply_transforms(obj, location=False, rotation=True, scale=True):
    sel(obj)
    bpy.ops.object.transform_apply(location=location, rotation=rotation, scale=scale)


# --------------------------------------------------------------------------- #
# Lighting / world / camera
# --------------------------------------------------------------------------- #
def studio_world(top="#e8eef5", bottom="#9fb0c0", strength=1.0):
    """Vertical gradient world for soft stylized ambient."""
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    grad = nt.nodes.new("ShaderNodeTexGradient")
    grad.gradient_type = 'LINEAR'
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexcol(bottom)
    ramp.color_ramp.elements[1].color = hexcol(top)
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value[1] = R(90)  # make gradient vertical
    texco = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(texco.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_light(name, ltype, energy, location, rotation=(0, 0, 0), size=2.0,
              color="#ffffff"):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = hexcol(color)[:3]
    if ltype == 'AREA':
        ld.size = size
    if ltype == 'SUN':
        ld.angle = R(3)
    ob = bpy.data.objects.new(name, ld)
    _link(ob)
    ob.location = location
    ob.rotation_euler = rotation
    return ob


def key_fill_rim(scale=1.0, key_energy=1500, ground=True):
    """Classic stylized 3-area-light rig + soft sun. Energies in watts."""
    add_light("Key", 'AREA', key_energy * scale, (3.5, -3.5, 5.0),
              (R(40), R(8), R(40)), size=6, color="#fff4e2")
    add_light("Fill", 'AREA', key_energy * 0.35 * scale, (-4.5, -2.0, 2.5),
              (R(70), 0, R(-55)), size=8, color="#dce8ff")
    add_light("Rim", 'AREA', key_energy * 0.6 * scale, (0.5, 4.5, 3.0),
              (R(120), 0, R(8)), size=5, color="#ffffff")
    sun = add_light("Sun", 'SUN', 1.5, (0, 0, 10), (R(35), R(15), R(25)))
    return sun


def add_ground(color="#c9d3dd", size=40):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
    ob = bm_to_obj(bm, "Ground", material("Ground", color, roughness=0.9))
    return ob


def add_camera(name="Cam"):
    cd = bpy.data.cameras.new(name)
    cd.lens = 70  # mild telephoto: flatter, product-shot feel
    ob = bpy.data.objects.new(name, cd)
    _link(ob)
    bpy.context.scene.camera = ob
    return ob


def _bounds(objs):
    pts = []
    for o in objs:
        for c in o.bound_box:
            pts.append(o.matrix_world @ Vector(c))
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx, (mn + mx) / 2, (mx - mn).length / 2


def frame(cam, targets, azimuth=35, elevation=22, margin=1.30):
    """Aim+position camera so all `targets` fit, from given az/el (degrees)."""
    mn, mx, center, radius = _bounds(targets)
    fov = cam.data.angle
    dist = radius / math.sin(fov / 2) * margin
    az, el = R(azimuth), R(elevation)
    cam.location = Vector((
        center.x + dist * math.cos(el) * math.sin(az),
        center.y - dist * math.cos(el) * math.cos(az),
        center.z + dist * math.sin(el),
    ))
    direction = center - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()


# --------------------------------------------------------------------------- #
# Render
# --------------------------------------------------------------------------- #
def _configure_eevee(res=720, samples=64):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    ev = sc.eevee
    if hasattr(ev, "taa_render_samples"):
        ev.taa_render_samples = samples
    for attr, val in (("use_raytracing", True), ("use_shadows", True),
                      ("use_bloom", True)):
        if hasattr(ev, attr):
            try:
                setattr(ev, attr, val)
            except Exception:
                pass
    # View transform: prefer Khronos PBR Neutral (built for glTF asset preview,
    # keeps saturation), fall back to Standard, then AgX.
    for vt in ('Khronos PBR Neutral', 'Standard', 'AgX'):
        try:
            sc.view_settings.view_transform = vt
            break
        except Exception:
            continue
    sc.view_settings.look = 'None'


def render_views(targets, prefix, views=None, res=720, samples=64):
    """Render a list of (az, el) views; returns list of output paths."""
    if views is None:
        views = [("hero", 35, 22), ("front", 0, 8), ("side", 90, 8),
                 ("back", 200, 26)]
    _configure_eevee(res, samples)
    cam = bpy.context.scene.camera or add_camera()
    paths = []
    for label, az, el in views:
        frame(cam, targets, azimuth=az, elevation=el)
        p = os.path.join(OUT_REND, f"{prefix}_{label}.png")
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    return paths


# --------------------------------------------------------------------------- #
# Stats / export
# --------------------------------------------------------------------------- #
def tri_count(objs):
    total = 0
    for o in objs:
        if o.type != 'MESH':
            continue
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        total += sum(max(0, len(p.vertices) - 2) for p in me.polygons)
    return total


def export_glb(objs, name):
    """Export only `objs` to a game-ready GLB (modifiers applied, +Y up)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    path = os.path.join(OUT_GLB, f"{name}.glb")
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,          # apply modifiers -> baked game mesh
        export_yup=True,
        export_materials='EXPORT',
        export_cameras=False,
        export_lights=False,
    )
    return path


def save_blend(name):
    path = os.path.join(OUT_BLEND, f"{name}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    return path


def report(objs, name):
    tris = tri_count(objs)
    print(f"::ASSET:: {name} tris={tris} objects={len(objs)}")
    return tris
