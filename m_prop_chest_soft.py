"""Soft/Pixar treasure chest — real PBR wood, glossy gold/metal, rounded beveled
forms, HDRI studio light."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft

bp.reset_scene()
TEX = bp.TEX

# --- materials ------------------------------------------------------------ #
wood = bp.pbr_material("WoodPBR",
                       color_path=os.path.join(TEX, "wood_color.jpg"),
                       rough_path=os.path.join(TEX, "wood_rough.jpg"),
                       normal_path=os.path.join(TEX, "wood_normal.png"),
                       tiling=2.2)
# soft varnished sheen on the wood
_wb = wood.node_tree.nodes.get("Principled BSDF")
_wb.inputs["Coat Weight"].default_value = 0.25
_wb.inputs["Coat Roughness"].default_value = 0.2

iron = soft.soft_material("Iron", "#3a4049", roughness=0.3, metallic=0.95, coat=0.1)
gold = soft.soft_material("Gold", "#e7b23e", roughness=0.18, metallic=1.0, coat=0.3, coat_rough=0.05)
dark = soft.soft_material("Keyhole", "#15110d", roughness=0.3, coat=0.4)

parts = []

# --- body + rounded lid (wood) -------------------------------------------- #
body = bp.cube("Body", size=(1.2, 0.8, 0.5), location=(0, 0, 0.25), mat=wood)
parts.append(body)
lid = bp.cylinder("Lid", radius=0.4, depth=1.1, verts=20, mat=wood)
lid.rotation_euler = (0, bp.R(90), 0)
bp.apply_transforms(lid)
lid.location = (0, 0, 0.5)
parts.append(lid)

# --- iron bands ----------------------------------------------------------- #
rim = bp.cube("Rim", size=(1.26, 0.86, 0.08), location=(0, 0, 0.5), mat=iron)
parts.append(rim)
for i, x in enumerate((-0.36, 0.36)):
    parts.append(bp.cube(f"Strap{i}", size=(0.1, 0.06, 0.52), location=(x, -0.41, 0.25), mat=iron))
    parts.append(bp.cube(f"StrapLid{i}", size=(0.1, 0.06, 0.18), location=(x, -0.36, 0.78), mat=iron))
for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(bp.cube("Bracket", size=(0.12, 0.12, 0.52),
                             location=(sx * 0.57, sy * 0.37, 0.25), mat=iron))
        parts.append(bp.cube("Foot", size=(0.16, 0.16, 0.12),
                             location=(sx * 0.5, sy * 0.3, -0.04), mat=iron))

# --- gold lock + keyhole -------------------------------------------------- #
parts.append(bp.cube("Lock", size=(0.24, 0.06, 0.26), location=(0, -0.41, 0.5), mat=gold))
parts.append(bp.cube("KeyHole", size=(0.05, 0.05, 0.12), location=(0, -0.45, 0.48), mat=dark))

# --- assemble ------------------------------------------------------------- #
chest = bp.join(parts, name="TreasureChest")
bp.uv_smart_project(chest, angle=66, island_margin=0.02)
soft.soft_round(chest, subdiv=0, bevel_w=0.03, bevel_seg=3)   # rounded edges, no melt
bp.set_origin_bottom(chest)

# --- present -------------------------------------------------------------- #
soft.studio_backdrop(light_strength=1.0, bg_top="#f2efe9", bg_bottom="#d9cfc1")
soft.soft_key(energy=400)
soft.soft_rim(energy=220)
bp.add_ground(color="#e6ddcf")
bp.add_camera()
soft.render_views([chest], "chest_soft", res=900, samples=160,
                  views=[("hero", 35, 22), ("front", 0, 10)])

bp.report([chest], "TreasureChest(soft)")
bp.export_glb([chest], "treasure_chest_soft")
bp.save_blend("treasure_chest_soft")
print("DONE chest_soft")
