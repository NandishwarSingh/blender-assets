"""Soft/Pixar wooden crate — PBR wood + varnish coat, rounded beveled edges,
iron brackets, HDRI studio light."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft

bp.reset_scene()
TEX = bp.TEX

wood = bp.pbr_material("WoodPBR",
                       color_path=os.path.join(TEX, "wood_color.jpg"),
                       rough_path=os.path.join(TEX, "wood_rough.jpg"),
                       normal_path=os.path.join(TEX, "wood_normal.png"),
                       tiling=1.6)
_wb = wood.node_tree.nodes.get("Principled BSDF")
_wb.inputs["Coat Weight"].default_value = 0.25
_wb.inputs["Coat Roughness"].default_value = 0.2

frame = soft.soft_material("CrateFrame", "#5b3c1e", roughness=0.55, sheen=0.2)
iron = soft.soft_material("CrateIron", "#3a3f47", roughness=0.28, metallic=0.95, coat=0.15)

parts = []
box = bp.cube("CrateBox", size=(0.92, 0.92, 0.92), location=(0, 0, 0.46))
bp.uv_smart_project(box, angle=66, island_margin=0.02)
bp.assign(box, wood)
parts.append(box)

for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(bp.cube("Post", size=(0.1, 0.1, 0.96), location=(sx * 0.46, sy * 0.46, 0.48), mat=frame))
for z in (0.04, 0.92):
    for sx in (-1, 1):
        parts.append(bp.cube("Rail", size=(0.1, 1.0, 0.1), location=(sx * 0.46, 0, z), mat=frame))
    for sy in (-1, 1):
        parts.append(bp.cube("Rail", size=(1.0, 0.1, 0.1), location=(0, sy * 0.46, z), mat=frame))
for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(bp.cube("Bracket", size=(0.14, 0.14, 0.14), location=(sx * 0.46, sy * 0.46, 0.04), mat=iron))
        parts.append(bp.cube("Bracket", size=(0.14, 0.14, 0.14), location=(sx * 0.46, sy * 0.46, 0.92), mat=iron))

crate = bp.join(parts, name="WoodenCrate")
soft.soft_round(crate, subdiv=0, bevel_w=0.025, bevel_seg=3)
bp.set_origin_bottom(crate)

soft.studio_backdrop(light_strength=1.0, bg_top="#f2efe9", bg_bottom="#dad0c2")
soft.soft_key(energy=400)
soft.soft_rim(energy=220)
bp.add_ground(color="#e6ddcf")
bp.add_camera()
soft.render_views([crate], "crate_soft", res=900, samples=160, views=[("hero", 35, 22), ("front", 0, 10)])

bp.report([crate], "WoodenCrate(soft)")
bp.export_glb([crate], "wooden_crate_soft")
bp.save_blend("wooden_crate_soft")
print("DONE crate_soft")
