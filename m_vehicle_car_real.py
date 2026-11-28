"""Photoreal toy car — Cycles, real car paint (clearcoat), glass, chrome, rubber.
Forward = +Y."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft
import bp_real as real

bp.reset_scene()

paint = bp.material("CarPaint", "#d8332b", roughness=0.28, metallic=0.1)
_pp = paint.node_tree.nodes.get("Principled BSDF")
_pp.inputs["Coat Weight"].default_value = 1.0
_pp.inputs["Coat Roughness"].default_value = 0.03
glass = bp.material("Glass", "#1d2a33", roughness=0.0, metallic=0.0)
_gl = glass.node_tree.nodes.get("Principled BSDF")
_gl.inputs["Transmission Weight"].default_value = 0.85
_gl.inputs["IOR"].default_value = 1.45
tire = bp.material("Tire", "#15171b", roughness=0.6)
hub = bp.material("Hub", "#cfd3d9", roughness=0.12, metallic=1.0)
chrome = bp.material("Chrome", "#c7ccd3", roughness=0.06, metallic=1.0)
head = bp.material("Headlight", "#fff4cc", roughness=0.1, emission="#fff4cc", emission_strength=10)
tail = bp.material("Taillight", "#3a0c0a", roughness=0.1, emission="#ff2a20", emission_strength=10)

WR = 0.36
parts = []
parts.append(bp.cube("Body", size=(1.16, 2.3, 0.56), location=(0, 0, WR + 0.27), mat=paint))
parts.append(bp.cube("Skirt", size=(1.18, 2.34, 0.16), location=(0, 0, WR + 0.02), mat=chrome))
parts.append(bp.cube("Greenhouse", size=(1.0, 1.32, 0.44), location=(0, -0.12, WR + 0.74), mat=glass))
parts.append(bp.cube("Roof", size=(0.96, 1.18, 0.16), location=(0, -0.16, WR + 0.96), mat=paint))
for i, (sx, sy) in enumerate([(-1, 1), (1, 1), (-1, -1), (1, -1)]):
    x, y = sx * 0.62, sy * 0.74
    t = bp.cylinder(f"Tire{i}", radius=WR, depth=0.24, verts=32, mat=tire)
    t.rotation_euler = (0, bp.R(90), 0); bp.apply_transforms(t); t.location = (x, y, WR); parts.append(t)
    h = bp.cylinder(f"Hub{i}", radius=0.15, depth=0.26, verts=18, mat=hub)
    h.rotation_euler = (0, bp.R(90), 0); bp.apply_transforms(h); h.location = (x, y, WR); parts.append(h)
for sx in (-1, 1):
    parts.append(bp.cube("Head", size=(0.2, 0.06, 0.14), location=(sx * 0.38, 1.16, WR + 0.28), mat=head))
    parts.append(bp.cube("Tail", size=(0.22, 0.06, 0.12), location=(sx * 0.38, -1.16, WR + 0.34), mat=tail))
parts.append(bp.cube("FrontBumper", size=(1.04, 0.14, 0.2), location=(0, 1.17, WR + 0.02), mat=chrome))
parts.append(bp.cube("RearBumper", size=(1.04, 0.14, 0.2), location=(0, -1.17, WR + 0.02), mat=chrome))
parts.append(bp.cube("Grille", size=(0.5, 0.06, 0.16), location=(0, 1.17, WR + 0.26), mat=chrome))

car = bp.join(parts, name="StylizedCar")
soft.soft_round(car, subdiv=1, bevel_w=0.03, bevel_seg=2)
bp.set_origin_bottom(car)

soft.studio_backdrop(light_strength=1.0, bg_top="#eef1f6", bg_bottom="#ccd5e0")
soft.soft_key(energy=400)
soft.soft_rim(energy=230)
bp.add_ground(color="#dde3ea")
bp.add_camera()
real.render_views([car], "car_real", res=1000, samples=220, views=[("hero", 40, 20), ("front", 8, 12)])

bp.report([car], "StylizedCar(real)")
bp.export_glb([car], "stylized_car_real")
bp.save_blend("stylized_car_real")
print("DONE car_real")
