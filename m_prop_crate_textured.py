"""Textured wooden crate — demonstrates the internet-texture pipeline:
CC0 PBR maps (Poly Haven 'plank_flooring_02') -> UV unwrap -> color/rough/normal
-> render -> GLB with embedded textures."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp

bp.reset_scene()
TEX = bp.TEX

wood = bp.pbr_material(
    "WoodPBR",
    color_path=os.path.join(TEX, "wood_color.jpg"),
    rough_path=os.path.join(TEX, "wood_rough.jpg"),
    normal_path=os.path.join(TEX, "wood_normal.png"),
    tiling=1.6,
)
frame = bp.material("CrateFrame", "#5b3c1e", roughness=0.7)
iron = bp.material("CrateIron", "#3a3f47", roughness=0.45, metallic=0.8)

parts = []

# --- textured box --------------------------------------------------------- #
box = bp.cube("CrateBox", size=(0.92, 0.92, 0.92), location=(0, 0, 0.46))
bp.uv_smart_project(box, angle=66, island_margin=0.02)
bp.assign(box, wood)
parts.append(box)

# --- corner posts (flat darker wood) -------------------------------------- #
for sx in (-1, 1):
    for sy in (-1, 1):
        p = bp.cube("Post", size=(0.1, 0.1, 0.96),
                    location=(sx * 0.46, sy * 0.46, 0.48), mat=frame)
        parts.append(p)

# --- top & bottom rails (flat darker wood) -------------------------------- #
for z in (0.04, 0.92):
    for sx in (-1, 1):
        parts.append(bp.cube("Rail", size=(0.1, 1.0, 0.1),
                             location=(sx * 0.46, 0, z), mat=frame))
    for sy in (-1, 1):
        parts.append(bp.cube("Rail", size=(1.0, 0.1, 0.1),
                             location=(0, sy * 0.46, z), mat=frame))

# --- iron corner brackets ------------------------------------------------- #
for sx in (-1, 1):
    for sy in (-1, 1):
        parts.append(bp.cube("Bracket", size=(0.14, 0.14, 0.14),
                             location=(sx * 0.46, sy * 0.46, 0.04), mat=iron))
        parts.append(bp.cube("Bracket", size=(0.14, 0.14, 0.14),
                             location=(sx * 0.46, sy * 0.46, 0.92), mat=iron))

# --- assemble ------------------------------------------------------------- #
crate = bp.join(parts, name="WoodenCrate")
bp.bevel(crate, width=0.02, segments=2, angle=bp.R(40))
bp.shade_smooth(crate, auto_angle=bp.R(34))
bp.set_origin_bottom(crate)

# --- present -------------------------------------------------------------- #
bp.studio_world(top="#eef1f6", bottom="#aeb9c6", strength=0.95)
bp.key_fill_rim()
bp.add_ground(color="#c4ccd6")
bp.add_camera()
bp.render_views([crate], "crate", res=720, samples=64,
                views=[("hero", 35, 22), ("front", 0, 10)])

bp.report([crate], "WoodenCrate(textured)")
bp.export_glb([crate], "wooden_crate_textured")
bp.save_blend("wooden_crate_textured")
print("DONE crate")
