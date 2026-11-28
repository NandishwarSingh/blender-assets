"""Photoreal treasure chest — Cycles, real PBR wood + riveted metal, gold shader."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft
import bp_real as real

bp.reset_scene()
TEX = bp.TEX

wood = real.pbr("WoodPBR", color=os.path.join(TEX, "wood_color.jpg"),
                rough=os.path.join(TEX, "wood_rough.jpg"),
                normal=os.path.join(TEX, "wood_normal.png"),
                tiling=2.2, normal_strength=1.2, coat=0.12)
metal = real.pbr("MetalPBR", color=os.path.join(TEX, "metal_color.jpg"),
                 rough=os.path.join(TEX, "metal_rough.jpg"),
                 metal=os.path.join(TEX, "metal_metal.jpg"),
                 normal=os.path.join(TEX, "metal_normal.png"),
                 tiling=2.5, normal_strength=1.0)
gold = bp.material("Gold", "#e8b540", roughness=0.2, metallic=1.0)
dark = bp.material("Keyhole", "#100c08", roughness=0.4)

parts = []
body = bp.cube("Body", size=(1.2, 0.8, 0.5), location=(0, 0, 0.25), mat=wood)
parts.append(body)
lid = bp.cylinder("Lid", radius=0.4, depth=1.1, verts=24, mat=wood)
lid.rotation_euler = (0, bp.R(90), 0); bp.apply_transforms(lid); lid.location = (0, 0, 0.5)
parts.append(lid)
rim = bp.cube("Rim", size=(1.26, 0.86, 0.08), location=(0, 0, 0.5), mat=metal)
parts.append(rim)
for i, x in enumerate((-0.36, 0.36)):
    parts.append(bp.cube(f"Strap{i}", size=(0.1, 0.06, 0.52), location=(x, -0.41, 0.25), mat=metal))
    parts.append(bp.cube(f"StrapLid{i}", size=(0.1, 0.06, 0.18), location=(x, -0.36, 0.78), mat=metal))
for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(bp.cube("Bracket", size=(0.12, 0.12, 0.52), location=(sx * 0.57, sy * 0.37, 0.25), mat=metal))
        parts.append(bp.cube("Foot", size=(0.16, 0.16, 0.12), location=(sx * 0.5, sy * 0.3, -0.04), mat=metal))
parts.append(bp.cube("Lock", size=(0.24, 0.06, 0.26), location=(0, -0.41, 0.5), mat=gold))
parts.append(bp.cube("KeyHole", size=(0.05, 0.05, 0.12), location=(0, -0.45, 0.48), mat=dark))

chest = bp.join(parts, name="TreasureChest")
bp.uv_smart_project(chest, angle=66, island_margin=0.02)
soft.soft_round(chest, subdiv=0, bevel_w=0.03, bevel_seg=3)
bp.set_origin_bottom(chest)

soft.studio_backdrop(light_strength=1.0, bg_top="#efe7d6", bg_bottom="#cbbda3")
soft.soft_key(energy=380)
soft.soft_rim(energy=200)
bp.add_ground(color="#ddd1bb")
bp.add_camera()
# Applying Medium-article techniques: depth of field (f/3.5) + photographic
# compositor (bloom + chromatic aberration + vignette).
real.render_views([chest], "chest_real", res=1000, samples=300,
                  views=[("hero", 35, 22)], margin=1.5,
                  dof_fstop=3.5, photographic=True)

bp.report([chest], "TreasureChest(real)")
bp.export_glb([chest], "treasure_chest_real")
bp.save_blend("treasure_chest_real")
print("DONE chest_real")
