"""Photoreal slime — Cycles, realistic translucent gummy (SSS + transmission),
glossy stylized eyes. Face on -Y."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft
import bp_real as real

bp.reset_scene()

# --- realistic gummy/jelly material --------------------------------------- #
gummy = bp.material("Gummy", "#46c265", roughness=0.04, metallic=0.0)
_g = gummy.node_tree.nodes.get("Principled BSDF")
_g.inputs["Transmission Weight"].default_value = 0.7
_g.inputs["IOR"].default_value = 1.33
_g.inputs["Subsurface Weight"].default_value = 0.35
_g.inputs["Subsurface Radius"].default_value = (0.3, 0.9, 0.4)
if "Subsurface Scale" in _g.inputs:
    _g.inputs["Subsurface Scale"].default_value = 0.4
_g.inputs["Coat Weight"].default_value = 0.5
_g.inputs["Coat Roughness"].default_value = 0.03

white = bp.material("EyeWhite", "#ffffff", roughness=0.06)
_w = white.node_tree.nodes.get("Principled BSDF"); _w.inputs["Coat Weight"].default_value = 1.0
pupil = bp.material("Pupil", "#100c0a", roughness=0.05)
_p = pupil.node_tree.nodes.get("Principled BSDF"); _p.inputs["Coat Weight"].default_value = 1.0
shine = bp.material("Shine", "#ffffff", roughness=0.1, emission="#ffffff", emission_strength=4)
blush = bp.material("Blush", "#ff7f93", roughness=0.4)
mouth = bp.material("Mouth", "#5a1712", roughness=0.2)
_m = mouth.node_tree.nodes.get("Principled BSDF"); _m.inputs["Coat Weight"].default_value = 0.6

parts = []
body = bp.ico("SlimeBody", radius=0.7, subdiv=3, location=(0, 0, 0.7), mat=gummy)
body.scale = (1.12, 1.0, 0.92); bp.apply_transforms(body)
for v in body.data.vertices:
    if v.co.z < -0.4:
        v.co.z = -0.4
bp.shade_smooth(body, auto_angle=bp.R(80))
parts.append(body)

for sx in (-1, 1):
    ex = sx * 0.27
    ew = bp.uvsphere("EyeW", radius=0.2, u=28, v=20, location=(ex, -0.70, 0.82), mat=white)
    ew.scale = (1, 0.85, 1.15); bp.apply_transforms(ew); bp.shade_smooth(ew); parts.append(ew)
    pu = bp.uvsphere("Pupil", radius=0.1, u=22, v=16, location=(ex, -0.85, 0.81), mat=pupil)
    pu.scale = (1, 0.8, 1.25); bp.apply_transforms(pu); bp.shade_smooth(pu); parts.append(pu)
    hi = bp.uvsphere("Shine", radius=0.04, u=12, v=8, location=(ex + 0.05, -0.93, 0.90), mat=shine)
    bp.shade_smooth(hi); parts.append(hi)

for sx in (-1, 1):
    bl = bp.ico("Blush", radius=0.11, subdiv=2, location=(sx * 0.46, -0.60, 0.56), mat=blush)
    bl.scale = (1.2, 0.22, 0.8); bp.apply_transforms(bl); bp.shade_smooth(bl); parts.append(bl)
mo = bp.uvsphere("Mouth", radius=0.13, u=24, v=16, location=(0, -0.76, 0.55), mat=mouth)
mo.scale = (1.4, 0.35, 0.7); bp.apply_transforms(mo); bp.shade_smooth(mo); parts.append(mo)

sl = bp.join(parts, name="SlimeCreature")
bp.set_origin_bottom(sl)

soft.studio_backdrop(light_strength=1.05, bg_top="#eaf3ee", bg_bottom="#ccdfd3")
soft.soft_key(energy=320)
soft.soft_rim(energy=170)
bp.add_ground(color="#dde9e1")
bp.add_camera()
real.render_views([sl], "slime_real", res=1000, samples=240, views=[("hero", 28, 16), ("front", 0, 8)])

bp.report([sl], "SlimeCreature(real)")
bp.export_glb([sl], "slime_creature_real")
bp.save_blend("slime_creature_real")
print("DONE slime_real")
