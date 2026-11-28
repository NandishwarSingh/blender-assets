"""Photoreal wooden crate — Cycles GPU, full PBR wood + metal, HDRI lighting."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft
import bp_real as real

bp.reset_scene()
TEX = bp.TEX

wood = real.pbr("WoodPBR",
                color=os.path.join(TEX, "wood_color.jpg"),
                rough=os.path.join(TEX, "wood_rough.jpg"),
                normal=os.path.join(TEX, "wood_normal.png"),
                tiling=1.5, normal_strength=1.2)
metal = real.pbr("MetalPBR",
                 color=os.path.join(TEX, "metal_color.jpg"),
                 rough=os.path.join(TEX, "metal_rough.jpg"),
                 metal=os.path.join(TEX, "metal_metal.jpg"),
                 normal=os.path.join(TEX, "metal_normal.png"),
                 tiling=2.0, normal_strength=1.0)

parts = []
box = bp.cube("CrateBox", size=(0.92, 0.92, 0.92), location=(0, 0, 0.46))
bp.uv_smart_project(box, angle=66, island_margin=0.02)
bp.assign(box, wood)
parts.append(box)

# all-wood frame (real crates are wood, not painted)
for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(bp.cube("Post", size=(0.1, 0.1, 0.96), location=(sx * 0.46, sy * 0.46, 0.48), mat=wood))
for z in (0.04, 0.92):
    for sx in (-1, 1):
        parts.append(bp.cube("Rail", size=(0.1, 1.0, 0.1), location=(sx * 0.46, 0, z), mat=wood))
    for sy in (-1, 1):
        parts.append(bp.cube("Rail", size=(1.0, 0.1, 0.1), location=(0, sy * 0.46, z), mat=wood))
# metal corner brackets
for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(bp.cube("Bracket", size=(0.15, 0.15, 0.15), location=(sx * 0.46, sy * 0.46, 0.04), mat=metal))
        parts.append(bp.cube("Bracket", size=(0.15, 0.15, 0.15), location=(sx * 0.46, sy * 0.46, 0.92), mat=metal))

crate = bp.join(parts, name="WoodenCrate")
bp.uv_smart_project(crate, angle=66, island_margin=0.02)
soft.soft_round(crate, subdiv=0, bevel_w=0.022, bevel_seg=3)
bp.set_origin_bottom(crate)

# --- present (Cycles + HDRI) ---------------------------------------------- #
soft.studio_backdrop(light_strength=1.0, bg_top="#eae3d6", bg_bottom="#c9bda9")
soft.soft_key(energy=350)
soft.soft_rim(energy=180)
bp.add_ground(color="#d8cdba")
bp.add_camera()
real.render_views([crate], "crate_real", res=1000, samples=200, views=[("hero", 35, 22), ("front", 0, 10)])

bp.report([crate], "WoodenCrate(real)")
bp.export_glb([crate], "wooden_crate_real")
bp.save_blend("wooden_crate_real")
print("DONE crate_real")
