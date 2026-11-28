"""Displaced rock — real micro-geometry from a displacement map + adaptive
subdivision (Cycles). 2K rock PBR. Proof of fine-grained surface detail."""
import sys, os, random
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft
import bp_real as real

bp.reset_scene()
random.seed(11)
TEX = bp.TEX

rockm = real.pbr("Rock",
                 color=os.path.join(TEX, "rock_color.jpg"),
                 rough=os.path.join(TEX, "rock_rough.jpg"),
                 normal=os.path.join(TEX, "rock_normal.png"),
                 disp=os.path.join(TEX, "rock_disp.png"),
                 disp_scale=0.05, tiling=1.3, normal_strength=1.0)

r = bp.ico("Rock", radius=0.5, subdiv=3, mat=rockm)
r.scale = (1.2, 0.92, 0.78)
bp.apply_transforms(r)
for v in r.data.vertices:                       # coarse boulder shape
    v.co.x += random.uniform(-1, 1) * 0.1
    v.co.y += random.uniform(-1, 1) * 0.1
    v.co.z += random.uniform(-1, 1) * 0.1
    if v.co.z < 0:
        v.co.z *= 0.35
bp.uv_smart_project(r, angle=66, island_margin=0.04)
bp.shade_smooth(r, auto_angle=bp.R(80))
real.adaptive(r, dicing=1.0)                    # render-time micro-detail
bp.set_origin_bottom(r)

soft.studio_backdrop(light_strength=1.0, bg_top="#e8eced", bg_bottom="#c4ccce")
soft.soft_key(energy=360)
soft.soft_rim(energy=190)
bp.add_ground(color="#cdd2d2")
bp.add_camera()
real.render_views([r], "rock_detail", res=1000, samples=200, views=[("hero", 35, 18)])
print("DONE rock_detail")
