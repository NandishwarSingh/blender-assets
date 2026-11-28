"""Stylized low-poly car — rounded body, glass greenhouse, wheels, emissive lights.
Forward = +Y. Length along Y, width along X."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp

bp.reset_scene()

# --- palette -------------------------------------------------------------- #
paint  = bp.material("CarPaint", "#d6453f", roughness=0.32)
glass  = bp.material("Glass",    "#243140", roughness=0.12, metallic=0.2)
tire   = bp.material("Tire",     "#1c1f24", roughness=0.6)
hub    = bp.material("Hub",      "#c9ccd2", roughness=0.3, metallic=0.7)
chrome = bp.material("Chrome",   "#2b2f36", roughness=0.35, metallic=0.8)
head   = bp.material("Headlight","#fff2c0", roughness=0.3, emission="#fff2c0", emission_strength=4)
tail   = bp.material("Taillight","#3a0c0a", roughness=0.3, emission="#ff3b30", emission_strength=4)

WR = 0.36   # wheel radius
parts = []

# --- main body ------------------------------------------------------------ #
body = bp.cube("Body", size=(1.16, 2.3, 0.56), location=(0, 0, WR + 0.27), mat=paint)
parts.append(body)

# subtle lower skirt (darker) for a 2-tone read
skirt = bp.cube("Skirt", size=(1.18, 2.34, 0.16), location=(0, 0, WR + 0.02), mat=chrome)
parts.append(skirt)

# --- cabin: glass greenhouse + roof --------------------------------------- #
glassbox = bp.cube("Greenhouse", size=(1.0, 1.32, 0.44), location=(0, -0.12, WR + 0.74), mat=glass)
parts.append(glassbox)
roof = bp.cube("Roof", size=(0.96, 1.18, 0.14), location=(0, -0.16, WR + 0.96), mat=paint)
parts.append(roof)

# --- wheels (tire + hubcap), axis along X --------------------------------- #
for i, (sx, sy) in enumerate([(-1, 1), (1, 1), (-1, -1), (1, -1)]):
    x, y = sx * 0.62, sy * 0.74
    t = bp.cylinder(f"Tire{i}", radius=WR, depth=0.24, verts=18, mat=tire)
    t.rotation_euler = (0, bp.R(90), 0)
    bp.apply_transforms(t)
    t.location = (x, y, WR)
    parts.append(t)
    h = bp.cylinder(f"Hub{i}", radius=0.15, depth=0.26, verts=10, mat=hub)
    h.rotation_euler = (0, bp.R(90), 0)
    bp.apply_transforms(h)
    h.location = (x, y, WR)
    parts.append(h)

# --- lights --------------------------------------------------------------- #
for sx in (-1, 1):
    hl = bp.cube("Head", size=(0.2, 0.06, 0.14), location=(sx * 0.38, 1.16, WR + 0.28), mat=head)
    parts.append(hl)
    tl = bp.cube("Tail", size=(0.22, 0.06, 0.12), location=(sx * 0.38, -1.16, WR + 0.34), mat=tail)
    parts.append(tl)

# --- bumpers + grille ----------------------------------------------------- #
fb = bp.cube("FrontBumper", size=(1.04, 0.12, 0.18), location=(0, 1.17, WR + 0.02), mat=chrome)
rb = bp.cube("RearBumper", size=(1.04, 0.12, 0.18), location=(0, -1.17, WR + 0.02), mat=chrome)
grille = bp.cube("Grille", size=(0.5, 0.06, 0.16), location=(0, 1.17, WR + 0.26), mat=chrome)
parts += [fb, rb, grille]

# --- assemble ------------------------------------------------------------- #
car = bp.join(parts, name="StylizedCar")
bp.bevel(car, width=0.05, segments=2, angle=bp.R(45))
bp.shade_smooth(car, auto_angle=bp.R(38))
bp.set_origin_bottom(car)

# --- present -------------------------------------------------------------- #
bp.studio_world(top="#eef1f6", bottom="#aeb9c6", strength=0.95)
bp.key_fill_rim()
bp.add_ground(color="#c4ccd6")
bp.add_camera()
bp.render_views([car], "car", res=720, samples=64,
                views=[("hero", 40, 22), ("front", 5, 12), ("side", 90, 10),
                       ("back", 205, 24)])

bp.report([car], "StylizedCar")
bp.export_glb([car], "stylized_car")
bp.save_blend("stylized_car")
print("DONE car")
