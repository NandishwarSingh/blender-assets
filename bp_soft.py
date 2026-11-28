"""
bp_soft.py — 'soft / Pixar' style layer on top of bp_common.

Adds: HDRI studio lighting with a clean gradient camera-backdrop, subsurface /
jelly / car-paint materials, a bevel+subdivision 'soft rounded' helper, and a
higher-quality EEVEE render config. Import alongside bp_common:

    import bp_common as bp
    import bp_soft as soft
"""
import os
import bpy
import bp_common as bp
from bp_common import R, hexcol

HDRI = os.path.join(bp.TEX, "studio.hdr")


# --------------------------------------------------------------------------- #
# World: HDRI lighting + clean gradient backdrop (camera-ray trick)
# --------------------------------------------------------------------------- #
def studio_backdrop(hdri=HDRI, light_strength=1.1, rot_z=R(40),
                    bg_top="#f4f6fa", bg_bottom="#d6dde8"):
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")

    # --- HDRI branch (used for lighting / reflections) ---
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(hdri, check_existing=True)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value[2] = rot_z
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    bg_hdri = nt.nodes.new("ShaderNodeBackground")
    bg_hdri.inputs["Strength"].default_value = light_strength
    nt.links.new(env.outputs["Color"], bg_hdri.inputs["Color"])

    # --- clean gradient branch (what the camera sees) ---
    grad = nt.nodes.new("ShaderNodeTexGradient")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexcol(bg_bottom)
    ramp.color_ramp.elements[1].color = hexcol(bg_top)
    gmap = nt.nodes.new("ShaderNodeMapping")
    gmap.inputs["Rotation"].default_value[1] = R(90)
    gtc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(gtc.outputs["Generated"], gmap.inputs["Vector"])
    nt.links.new(gmap.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(ramp.outputs["Color"], bg_cam.inputs["Color"])

    # --- mix: camera ray sees the gradient, everything else the HDRI ---
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg_hdri.outputs["Background"], mix.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return world


def soft_key(energy=400, loc=(3.2, -2.4, 4.2), size=8.0, color="#fff6ea"):
    """One big soft area light to add gentle form + a soft shadow over the HDRI."""
    return bp.add_light("SoftKey", 'AREA', energy, loc,
                        (R(42), R(6), R(38)), size=size, color=color)


def soft_rim(energy=250, loc=(-1.0, 3.6, 3.0), size=6.0, color="#eaf2ff"):
    return bp.add_light("SoftRim", 'AREA', energy, loc,
                        (R(115), 0, R(-10)), size=size, color=color)


# --------------------------------------------------------------------------- #
# Materials
# --------------------------------------------------------------------------- #
def _bsdf(m):
    return m.node_tree.nodes.get("Principled BSDF")


def soft_material(name, color, roughness=0.45, metallic=0.0, sss=0.0,
                  sss_radius=(0.25, 0.18, 0.12), sss_scale=0.3, coat=0.0,
                  coat_rough=0.1, sheen=0.0, emission=None, emission_strength=2.0):
    """Clean stylized material with optional subsurface + clearcoat sheen."""
    m = bp.material(name, color, roughness=roughness, metallic=metallic,
                    emission=emission, emission_strength=emission_strength)
    b = _bsdf(m)
    if sss > 0:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_radius
        if "Subsurface Scale" in b.inputs:
            b.inputs["Subsurface Scale"].default_value = sss_scale
    if coat > 0:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = coat_rough
    if sheen > 0:
        b.inputs["Sheen Weight"].default_value = sheen
    return m


def jelly_material(name, color, roughness=0.12, transmission=0.35, ior=1.3,
                   sss=0.9, sss_radius=(0.4, 0.9, 0.45), sss_scale=0.5):
    """Translucent gummy/jelly: heavy subsurface + a little transmission + wet coat."""
    m = bp.material(name, color, roughness=roughness, metallic=0.0)
    b = _bsdf(m)
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = sss_radius
    if "Subsurface Scale" in b.inputs:
        b.inputs["Subsurface Scale"].default_value = sss_scale
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["IOR"].default_value = ior
    b.inputs["Coat Weight"].default_value = 0.4
    b.inputs["Coat Roughness"].default_value = 0.06
    _enable_refraction(m)
    return m


def _enable_refraction(m):
    for attr in ("use_screen_refraction", "use_raytrace_refraction"):
        if hasattr(m, attr):
            try:
                setattr(m, attr, True)
            except Exception:
                pass


def paint_material(name, color, roughness=0.3, metallic=0.0, coat=0.8):
    """Glossy car-paint: base + strong clearcoat."""
    return soft_material(name, color, roughness=roughness, metallic=metallic,
                         coat=coat, coat_rough=0.04)


def glass_material(name, color="#9fd4e6", roughness=0.05, transmission=0.9, ior=1.45):
    m = bp.material(name, color, roughness=roughness, metallic=0.0)
    b = _bsdf(m)
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["IOR"].default_value = ior
    _enable_refraction(m)
    return m


# --------------------------------------------------------------------------- #
# Geometry: the soft 'bevel + subdivision' rounded look
# --------------------------------------------------------------------------- #
def soft_round(obj, subdiv=2, bevel_w=0.015, bevel_seg=2, bevel_angle=R(40)):
    """Hard-surface soft look: rounded support bevel, optional Catmull-Clark subdiv.
    Use subdiv=0 for chunky multi-part assets (subsurf would melt thin features)."""
    if bevel_w > 0:
        bp.bevel(obj, width=bevel_w, segments=bevel_seg, angle=bevel_angle)
    if subdiv >= 1:
        bp.subsurf(obj, levels=subdiv, render=subdiv)
    bp.shade_smooth(obj, auto_angle=R(60))
    return obj


def smooth_organic(obj, subdiv=2):
    """Organic soft look: pure subdivision, fully smooth."""
    bp.subsurf(obj, levels=subdiv, render=subdiv)
    bp.shade_smooth(obj, auto_angle=R(80))
    return obj


# --------------------------------------------------------------------------- #
# Quality render
# --------------------------------------------------------------------------- #
def configure_quality(res=900, samples=160):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = res
    sc.render.resolution_y = res
    sc.render.image_settings.file_format = 'PNG'
    ev = sc.eevee
    if hasattr(ev, "taa_render_samples"):
        ev.taa_render_samples = samples
    for attr, val in (("use_raytracing", True), ("use_shadows", True),
                      ("use_volumetric_shadows", True)):
        if hasattr(ev, attr):
            try:
                setattr(ev, attr, val)
            except Exception:
                pass
    # raytraced reflections quality
    if hasattr(ev, "ray_tracing_options"):
        try:
            ev.ray_tracing_options.use_denoise = True
        except Exception:
            pass
    for vt in ('Khronos PBR Neutral', 'AgX', 'Standard'):
        try:
            sc.view_settings.view_transform = vt
            break
        except Exception:
            continue
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.2


def render_views(targets, prefix, views=None, res=900, samples=160):
    if views is None:
        views = [("hero", 35, 22), ("front", 0, 10), ("side", 90, 8)]
    configure_quality(res, samples)
    cam = bpy.context.scene.camera or bp.add_camera()
    cam.data.lens = 80
    paths = []
    for label, az, el in views:
        bp.frame(cam, targets, azimuth=az, elevation=el, margin=1.35)
        p = os.path.join(bp.OUT_REND, f"{prefix}_{label}.png")
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    return paths
