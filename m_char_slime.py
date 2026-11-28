"""Stylized low-poly slime creature — glossy green blob, big eyes, blush, mouth.
Front = +Y."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp

bp.reset_scene()

# --- palette -------------------------------------------------------------- #
slime = bp.material("Slime",   "#5fc06a", roughness=0.2, metallic=0.0)
white = bp.material("EyeWhite", "#ffffff", roughness=0.18)
pupil = bp.material("Pupil",    "#141110", roughness=0.3)
shine = bp.material("Shine",    "#ffffff", roughness=0.1, emission="#ffffff", emission_strength=2.5)
blush = bp.material("Blush",    "#ff8a9a", roughness=0.45)
mouth = bp.material("Mouth",    "#3a120e", roughness=0.4)

parts = []

# --- body: squashed sphere with flat-ish base ----------------------------- #
body = bp.ico("SlimeBody", radius=0.7, subdiv=2, location=(0, 0, 0.7), mat=slime)
body.scale = (1.12, 1.0, 0.92)
bp.apply_transforms(body)
# flatten the bottom so it 'sits'
for v in body.data.vertices:
    if v.co.z < -0.4:
        v.co.z = -0.4
bp.shade_smooth(body, auto_angle=bp.R(60))
parts.append(body)

# --- eyes (white + pupil + highlight) — face is on -Y (toward camera) ----- #
for sx in (-1, 1):
    ex = sx * 0.27
    ew = bp.uvsphere("EyeW", radius=0.2, u=16, v=12, location=(ex, -0.70, 0.82), mat=white)
    ew.scale = (1, 0.85, 1.15)
    bp.apply_transforms(ew)
    bp.shade_smooth(ew)
    parts.append(ew)
    pu = bp.uvsphere("Pupil", radius=0.1, u=14, v=10, location=(ex, -0.85, 0.81), mat=pupil)
    pu.scale = (1, 0.8, 1.25)
    bp.apply_transforms(pu)
    bp.shade_smooth(pu)
    parts.append(pu)
    hi = bp.ico("Shine", radius=0.04, subdiv=1, location=(ex + 0.05, -0.93, 0.90), mat=shine)
    parts.append(hi)

# --- blush cheeks (flat discs lying on the surface) ----------------------- #
for sx in (-1, 1):
    bl = bp.ico("Blush", radius=0.11, subdiv=2, location=(sx * 0.46, -0.60, 0.56), mat=blush)
    bl.scale = (1.2, 0.25, 0.8)
    bp.apply_transforms(bl)
    bp.shade_smooth(bl)
    parts.append(bl)

# --- mouth (small open smile) --------------------------------------------- #
mo = bp.uvsphere("Mouth", radius=0.13, u=16, v=10, location=(0, -0.76, 0.55), mat=mouth)
mo.scale = (1.4, 0.35, 0.7)
bp.apply_transforms(mo)
bp.shade_smooth(mo)
parts.append(mo)

# --- assemble ------------------------------------------------------------- #
sl = bp.join(parts, name="SlimeCreature")
bp.set_origin_bottom(sl)

# --- present -------------------------------------------------------------- #
bp.studio_world(top="#eaf3ee", bottom="#b3c8bd", strength=0.9)
bp.key_fill_rim()
bp.add_ground(color="#c2d2c8")
bp.add_camera()
bp.render_views([sl], "slime", res=720, samples=64,
                views=[("hero", 28, 16), ("front", 0, 8), ("side", 80, 10)])

bp.report([sl], "SlimeCreature")
bp.export_glb([sl], "slime_creature")
bp.save_blend("slime_creature")
print("DONE slime")
