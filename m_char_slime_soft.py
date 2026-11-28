"""Soft/Pixar slime — translucent jelly SSS blob, glossy eyes, soft studio light.
Face on -Y (toward camera)."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft

bp.reset_scene()

# --- materials ------------------------------------------------------------ #
jelly = soft.jelly_material("SlimeJelly", "#4fc468",
                            sss_radius=(0.35, 0.95, 0.45), sss_scale=0.55,
                            transmission=0.3, roughness=0.1)
white = soft.soft_material("EyeWhite", "#ffffff", roughness=0.1, coat=1.0, coat_rough=0.03)
pupil = soft.soft_material("Pupil", "#171210", roughness=0.08, coat=1.0, coat_rough=0.02)
shine = bp.material("Shine", "#ffffff", roughness=0.1, emission="#ffffff", emission_strength=3)
blush = soft.soft_material("Blush", "#ff8597", roughness=0.5, sss=0.4,
                           sss_radius=(0.5, 0.25, 0.25), sss_scale=0.3)
mouth = soft.soft_material("Mouth", "#5a1712", roughness=0.25, coat=0.6)

parts = []

# --- body: smooth jelly blob ---------------------------------------------- #
body = bp.ico("SlimeBody", radius=0.7, subdiv=3, location=(0, 0, 0.7), mat=jelly)
body.scale = (1.12, 1.0, 0.92)
bp.apply_transforms(body)
for v in body.data.vertices:          # flat-ish sitting base
    if v.co.z < -0.4:
        v.co.z = -0.4
bp.shade_smooth(body, auto_angle=bp.R(80))
parts.append(body)

# --- eyes (white + pupil + highlight) on -Y ------------------------------- #
for sx in (-1, 1):
    ex = sx * 0.27
    ew = bp.uvsphere("EyeW", radius=0.2, u=28, v=20, location=(ex, -0.70, 0.82), mat=white)
    ew.scale = (1, 0.85, 1.15)
    bp.apply_transforms(ew)
    bp.shade_smooth(ew)
    parts.append(ew)
    pu = bp.uvsphere("Pupil", radius=0.1, u=22, v=16, location=(ex, -0.85, 0.81), mat=pupil)
    pu.scale = (1, 0.8, 1.25)
    bp.apply_transforms(pu)
    bp.shade_smooth(pu)
    parts.append(pu)
    hi = bp.uvsphere("Shine", radius=0.04, u=12, v=8, location=(ex + 0.05, -0.93, 0.90), mat=shine)
    bp.shade_smooth(hi)
    parts.append(hi)

# --- blush + mouth -------------------------------------------------------- #
for sx in (-1, 1):
    bl = bp.ico("Blush", radius=0.11, subdiv=2, location=(sx * 0.46, -0.60, 0.56), mat=blush)
    bl.scale = (1.2, 0.22, 0.8)
    bp.apply_transforms(bl)
    bp.shade_smooth(bl)
    parts.append(bl)

mo = bp.uvsphere("Mouth", radius=0.13, u=24, v=16, location=(0, -0.76, 0.55), mat=mouth)
mo.scale = (1.4, 0.35, 0.7)
bp.apply_transforms(mo)
bp.shade_smooth(mo)
parts.append(mo)

# --- assemble ------------------------------------------------------------- #
sl = bp.join(parts, name="SlimeCreature")
bp.set_origin_bottom(sl)

# --- present -------------------------------------------------------------- #
soft.studio_backdrop(light_strength=1.0, bg_top="#eaf3ee", bg_bottom="#cfe0d6")
soft.soft_key(energy=350)
soft.soft_rim(energy=180)
bp.add_ground(color="#dfe9e2")
bp.add_camera()
soft.render_views([sl], "slime_soft", res=900, samples=160,
                  views=[("hero", 28, 16), ("front", 0, 8)])

bp.report([sl], "SlimeCreature(soft)")
bp.export_glb([sl], "slime_creature_soft")
bp.save_blend("slime_creature_soft")
print("DONE slime_soft")
