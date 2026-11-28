"""
bp_real.py — photoreal Cycles layer.

Renders with Cycles (path-traced GI, real shadows/reflections/SSS) on the Metal
GPU, full PBR materials (albedo/roughness/metallic/normal), AgX tonemapping.
Reuses bp_soft.studio_backdrop / soft_key for HDRI lighting.

    import bp_common as bp
    import bp_soft as soft
    import bp_real as real
"""
import os
import bpy
import addon_utils
import bp_common as bp
import bp_soft as soft
from bp_common import R


# --------------------------------------------------------------------------- #
# Cycles configuration (GPU / Metal)
# --------------------------------------------------------------------------- #
def configure_cycles(samples=180, res=1000, denoise=True, max_bounces=12):
    addon_utils.enable('cycles', default_set=True, persistent=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except Exception as e:
        print("GPU setup failed, CPU fallback:", e)
        sc.cycles.device = 'CPU'
    cy = sc.cycles
    cy.samples = samples
    cy.use_denoising = denoise
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.01
    cy.max_bounces = max_bounces
    cy.diffuse_bounces = 4
    cy.glossy_bounces = 6
    cy.transmission_bounces = 8
    cy.caustics_reflective = True
    cy.caustics_refractive = True
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    # AgX = filmic, photographic highlight rolloff
    for vt in ('AgX', 'Filmic', 'Standard'):
        try:
            sc.view_settings.view_transform = vt
            break
        except Exception:
            continue
    for look in ('AgX - Base Contrast', 'Medium High Contrast', 'None'):
        try:
            sc.view_settings.look = look
            break
        except Exception:
            continue
    sc.view_settings.exposure = 0.3


# --------------------------------------------------------------------------- #
# Full PBR material from disk maps (Cycles gives real AO via GI, so no AO map)
# --------------------------------------------------------------------------- #
def pbr(name, color, rough=None, metal=None, normal=None, disp=None,
        disp_scale=0.04, tiling=1.0, normal_strength=1.0, coat=0.0,
        base_metallic=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (tiling, tiling, tiling)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    def tex(path, noncolor=False):
        im = bpy.data.images.load(path, check_existing=True)
        if noncolor:
            im.colorspace_settings.name = 'Non-Color'
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = im
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    nt.links.new(tex(color).outputs["Color"], bsdf.inputs["Base Color"])
    if rough:
        nt.links.new(tex(rough, True).outputs["Color"], bsdf.inputs["Roughness"])
    if metal:
        nt.links.new(tex(metal, True).outputs["Color"], bsdf.inputs["Metallic"])
    elif base_metallic is not None:
        bsdf.inputs["Metallic"].default_value = base_metallic
    if normal:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex(normal, True).outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.12
    if disp:
        dtex = tex(disp, True)
        dnode = nt.nodes.new("ShaderNodeDisplacement")
        dnode.inputs["Scale"].default_value = disp_scale
        dnode.inputs["Midlevel"].default_value = 0.5
        nt.links.new(dtex.outputs["Color"], dnode.inputs["Height"])
        out = nt.nodes.get("Material Output")
        nt.links.new(dnode.outputs["Displacement"], out.inputs["Displacement"])
        m.displacement_method = 'BOTH'   # true displacement + bump for fine detail
    return m


def adaptive(obj, dicing=1.0):
    """Real micro-geometry: adaptive Catmull-Clark subdivision driven by the
    displacement map at render time (Cycles only). Lower dicing = finer."""
    sub = obj.modifiers.new("AdaptiveSubdiv", 'SUBSURF')
    sub.subdivision_type = 'CATMULL_CLARK'
    sub.use_adaptive_subdivision = True
    bpy.context.scene.cycles.dicing_rate = dicing
    bpy.context.scene.cycles.preview_dicing_rate = dicing
    return sub


def enable_dof(cam, targets, fstop=4.0):
    """Depth of field — the #1 'breaks photorealism if absent' tip from the
    Medium articles. Focus locked on the subject's bounding-box centre."""
    _, _, center, _ = bp._bounds(targets)
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = (cam.location - center).length


def photographic_compositor(ca=0.012, glow_strength=0.08, glow_size=0.45):
    """Subtle bloom + chromatic aberration in-render (Blender 5.1 compositor API:
    node settings are now input sockets on a scene compositing_node_group).
    Vignette + grain are applied as a post step (see post_grade.sh) — the 5.1
    EllipseMask socket API is fiddly and post-grading is more reliable."""
    sc = bpy.context.scene
    try:
        if not hasattr(sc, "compositing_node_group"):
            return
        ng = bpy.data.node_groups.new("PhotoComp", 'CompositorNodeTree')
        sc.compositing_node_group = ng
        rl = ng.nodes.new('CompositorNodeRLayers')
        img = rl.outputs['Image']
        if glow_strength:
            g = ng.nodes.new('CompositorNodeGlare')
            for nm, val in (('Type', 'FOG_GLOW'), ('Threshold', 0.9),
                            ('Strength', glow_strength), ('Size', glow_size)):
                if nm in g.inputs:
                    try:
                        g.inputs[nm].default_value = val
                    except Exception:
                        pass
            ng.links.new(img, g.inputs['Image']); img = g.outputs['Image']
        if ca:
            ld = ng.nodes.new('CompositorNodeLensdist')
            if 'Dispersion' in ld.inputs:
                ld.inputs['Dispersion'].default_value = ca
            ng.links.new(img, ld.inputs['Image']); img = ld.outputs['Image']
        comp = ng.nodes.new('CompositorNodeComposite')
        ng.links.new(img, comp.inputs['Image'])
    except Exception as e:
        print("compositor setup skipped:", e)


def render_views(targets, prefix, views=None, res=1000, samples=180, margin=1.4,
                 dof_fstop=None, photographic=False):
    if views is None:
        views = [("hero", 35, 22), ("front", 0, 10)]
    configure_cycles(samples, res)
    if photographic:
        photographic_compositor()
    cam = bpy.context.scene.camera or bp.add_camera()
    cam.data.lens = 85
    paths = []
    for label, az, el in views:
        bp.frame(cam, targets, azimuth=az, elevation=el, margin=margin)
        if dof_fstop:
            enable_dof(cam, targets, fstop=dof_fstop)
        p = os.path.join(bp.OUT_REND, f"{prefix}_{label}.png")
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    return paths
