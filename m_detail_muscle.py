"""GAME-READY fine detail demo — veins / muscle striations / skin pores generated
as REAL geometry on a high-poly, baked (selected-to-active) into a tangent-space
NORMAL MAP on a 320-tri low-poly game mesh. Exports GLB with tangents."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft
import bp_real as real
import bp_game as game

bp.reset_scene()

# --- low-poly limb (forearm-ish capsule with a bulge) --------------------- #
low = bp.ico("Muscle_LOW", radius=0.18, subdiv=3)
low.scale = (1.0, 1.0, 2.6)
bp.apply_transforms(low)
for v in low.data.vertices:
    zf = max(0.0, 1.0 - (v.co.z / 0.48) ** 2)
    s = 1.0 + 0.26 * zf
    v.co.x *= s
    v.co.y *= s
bp.uv_smart_project(low, angle=66, island_margin=0.04)
bp.shade_smooth(low, auto_angle=bp.R(80))
skin = soft.soft_material("Skin", "#c1846a", roughness=0.42, sss=0.18,
                          sss_radius=(0.9, 0.4, 0.25), sss_scale=0.12)
low.data.materials.append(skin)

# --- high-poly: same shape + subdivision + REAL displaced detail ---------- #
high = game.duplicate(low, "Muscle_HIGH")
high.data.materials.clear()
bp.subsurf(high, levels=5, render=5)

# noise_scale = FEATURE SIZE in object units (limb ~0.5u) -> small = fine/high-freq
striations = game.legacy_tex("striations", 'WOOD', noise_scale=0.09,
                             wood_type='BANDNOISE', turbulence=4.0, noise_depth=2)
veins = game.legacy_tex("veins", 'MARBLE', noise_scale=0.13,
                        marble_type='SHARP', turbulence=6.0, noise_depth=2)
pores = game.legacy_tex("pores", 'STUCCI', noise_scale=0.03, stucci_type='PLASTIC')

game.add_displace(high, striations, strength=0.010, mid=0.5)
game.add_displace(high, veins, strength=0.016, mid=0.45)    # crisp raised veins
game.add_displace(high, pores, strength=0.005, mid=0.5)
bp.shade_smooth(high, auto_angle=bp.R(80))

# --- bake high -> low tangent normal map (over-driven so it reads) -------- #
nrm_path, nrm_img = game.bake_normal(high, low, size=2048, ray=0.12, cage=0.07,
                                     margin=16, normal_strength=1.6)
print("BAKED:", nrm_path)

# --- present the game mesh (high hidden) ---------------------------------- #
high.hide_render = True
high.hide_set(True)
bp.set_origin_bottom(low)
soft.studio_backdrop(light_strength=0.7, bg_top="#eceef2", bg_bottom="#cdd2da")
soft.soft_key(energy=300)
# grazing sun rakes across the surface to reveal the baked relief
bp.add_light("Graze", 'SUN', 3.5, (0, 0, 5), (bp.R(72), 0, bp.R(25)))
bp.add_ground(color="#d6dade")
bp.add_camera()
real.render_views([low], "muscle_game", res=1000, samples=150,
                  views=[("hero", 30, 10), ("detail", 62, 4)], margin=1.25)

print("::ASSET:: Muscle_LOW tris =", bp.tri_count([low]))
game.export_glb_game([low], "muscle_limb_game")
bp.save_blend("muscle_limb_game")
print("DONE muscle_game")
