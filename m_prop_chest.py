"""Stylized low-poly treasure chest — wood body + rounded lid, iron bands, gold lock."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
from mathutils import Vector

bp.reset_scene()

# --- palette -------------------------------------------------------------- #
wood   = bp.material("Wood",     "#9c6b3c", roughness=0.62)
wood_l = bp.material("WoodLid",  "#a9763f", roughness=0.6)
iron   = bp.material("Iron",     "#2f343c", roughness=0.42, metallic=0.85)
gold   = bp.material("Gold",     "#e0a93a", roughness=0.26, metallic=1.0)
dark   = bp.material("Keyhole",  "#120f0c", roughness=0.5)

parts = []

# --- body ----------------------------------------------------------------- #
body = bp.cube("Body", size=(1.2, 0.8, 0.5), location=(0, 0, 0.25), mat=wood)
parts.append(body)

# --- rounded lid (cylinder along X) --------------------------------------- #
lid = bp.cylinder("Lid", radius=0.4, depth=1.1, verts=14, mat=wood_l)
lid.rotation_euler = (0, bp.R(90), 0)
bp.apply_transforms(lid)
lid.location = (0, 0, 0.5)
parts.append(lid)

# --- seam rim (iron band where lid meets body) ---------------------------- #
rim = bp.cube("Rim", size=(1.26, 0.86, 0.08), location=(0, 0, 0.5), mat=iron)
parts.append(rim)

# --- front iron straps ---------------------------------------------------- #
for i, x in enumerate((-0.36, 0.36)):
    s = bp.cube(f"Strap{i}", size=(0.1, 0.06, 0.52), location=(x, -0.41, 0.25), mat=iron)
    parts.append(s)
    # matching strap segment riding up over the lid
    sl = bp.cube(f"StrapLid{i}", size=(0.1, 0.06, 0.18), location=(x, -0.36, 0.78), mat=iron)
    parts.append(sl)

# --- corner brackets (iron) ----------------------------------------------- #
for sx in (-1, 1):
    for sy in (-1, 1):
        b = bp.cube("Bracket", size=(0.12, 0.12, 0.52),
                    location=(sx * 0.57, sy * 0.37, 0.25), mat=iron)
        parts.append(b)

# --- gold lock plate + keyhole -------------------------------------------- #
lock = bp.cube("Lock", size=(0.24, 0.06, 0.26), location=(0, -0.41, 0.5), mat=gold)
parts.append(lock)
kh = bp.cube("KeyHole", size=(0.05, 0.05, 0.12), location=(0, -0.45, 0.48), mat=dark)
parts.append(kh)

# --- feet ----------------------------------------------------------------- #
for sx in (-1, 1):
    for sy in (-1, 1):
        f = bp.cube("Foot", size=(0.16, 0.16, 0.12),
                    location=(sx * 0.5, sy * 0.3, -0.04), mat=iron)
        parts.append(f)

# --- assemble ------------------------------------------------------------- #
chest = bp.join(parts, name="TreasureChest")
bp.bevel(chest, width=0.022, segments=2, angle=bp.R(40))
bp.shade_smooth(chest, auto_angle=bp.R(34))
bp.set_origin_bottom(chest)

# --- present -------------------------------------------------------------- #
bp.studio_world()
bp.key_fill_rim()
bp.add_ground()
bp.add_camera()
bp.render_views([chest], "chest", res=720, samples=64)

bp.report([chest], "TreasureChest")
bp.export_glb([chest], "treasure_chest")
bp.save_blend("treasure_chest")
print("DONE chest")
