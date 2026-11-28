"""Soft/Pixar car — glossy clearcoat paint, tinted glass, rubber tires, chrome,
emissive lights, rounded body. Forward = +Y."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft

bp.reset_scene()

# --- materials ------------------------------------------------------------ #
paint  = soft.paint_material("CarPaint", "#e0473f", roughness=0.22, coat=0.95)
glass  = soft.glass_material("Glass", "#27424f", roughness=0.04, transmission=0.55, ior=1.45)
tire   = soft.soft_material("Tire", "#1b1e23", roughness=0.55, sheen=0.2)
hub    = soft.soft_material("Hub", "#d4d8de", roughness=0.18, metallic=0.95, coat=0.2)
chrome = soft.soft_material("Chrome", "#39404a", roughness=0.22, metallic=0.95, coat=0.2)
head   = bp.material("Headlight", "#fff3c6", roughness=0.2, emission="#fff3c6", emission_strength=6)
tail   = bp.material("Taillight", "#3a0c0a", roughness=0.2, emission="#ff3b30", emission_strength=6)

WR = 0.36
parts = []

body = bp.cube("Body", size=(1.16, 2.3, 0.56), location=(0, 0, WR + 0.27), mat=paint)
parts.append(body)
skirt = bp.cube("Skirt", size=(1.18, 2.34, 0.16), location=(0, 0, WR + 0.02), mat=chrome)
parts.append(skirt)

glassbox = bp.cube("Greenhouse", size=(1.0, 1.32, 0.44), location=(0, -0.12, WR + 0.74), mat=glass)
parts.append(glassbox)
roof = bp.cube("Roof", size=(0.96, 1.18, 0.16), location=(0, -0.16, WR + 0.96), mat=paint)
parts.append(roof)

for i, (sx, sy) in enumerate([(-1, 1), (1, 1), (-1, -1), (1, -1)]):
    x, y = sx * 0.62, sy * 0.74
    t = bp.cylinder(f"Tire{i}", radius=WR, depth=0.24, verts=28, mat=tire)
    t.rotation_euler = (0, bp.R(90), 0); bp.apply_transforms(t); t.location = (x, y, WR)
    parts.append(t)
    h = bp.cylinder(f"Hub{i}", radius=0.15, depth=0.26, verts=16, mat=hub)
    h.rotation_euler = (0, bp.R(90), 0); bp.apply_transforms(h); h.location = (x, y, WR)
    parts.append(h)

for sx in (-1, 1):
    parts.append(bp.cube("Head", size=(0.2, 0.06, 0.14), location=(sx * 0.38, 1.16, WR + 0.28), mat=head))
    parts.append(bp.cube("Tail", size=(0.22, 0.06, 0.12), location=(sx * 0.38, -1.16, WR + 0.34), mat=tail))

parts.append(bp.cube("FrontBumper", size=(1.04, 0.14, 0.2), location=(0, 1.17, WR + 0.02), mat=chrome))
parts.append(bp.cube("RearBumper", size=(1.04, 0.14, 0.2), location=(0, -1.17, WR + 0.02), mat=chrome))
parts.append(bp.cube("Grille", size=(0.5, 0.06, 0.16), location=(0, 1.17, WR + 0.26), mat=chrome))

car = bp.join(parts, name="StylizedCar")
soft.soft_round(car, subdiv=1, bevel_w=0.03, bevel_seg=2)   # rounded Pixar body
bp.set_origin_bottom(car)

# --- present -------------------------------------------------------------- #
soft.studio_backdrop(light_strength=1.05, bg_top="#eef1f6", bg_bottom="#cfd7e2")
soft.soft_key(energy=420)
soft.soft_rim(energy=240)
bp.add_ground(color="#dfe5ec")
bp.add_camera()
soft.render_views([car], "car_soft", res=900, samples=160,
                  views=[("hero", 40, 22), ("front", 5, 12), ("back", 205, 24)])

bp.report([car], "StylizedCar(soft)")
bp.export_glb([car], "stylized_car_soft")
bp.save_blend("stylized_car_soft")
print("DONE car_soft")
