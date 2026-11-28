"""Chocolate doughnut — dough torus (organic lumps) + drippy chocolate icing
+ scattered sprinkles. Cycles render. The classic."""
import sys, os, math, random
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import bp_common as bp
import bp_soft as soft
import bp_real as real

bp.reset_scene()
random.seed(7)

# --- materials ------------------------------------------------------------ #
dough_m = soft.soft_material("Dough", "#c2894c", roughness=0.62, sss=0.3,
                             sss_radius=(0.7, 0.4, 0.22), sss_scale=0.25)
choc_m = soft.soft_material("Chocolate", "#3a1c0e", roughness=0.26, coat=0.6,
                            coat_rough=0.12, sss=0.18, sss_radius=(0.4, 0.18, 0.1), sss_scale=0.12)
sprinkle_cols = ["#e8487a", "#f4d83f", "#48b6e8", "#57c76a", "#f4f0e8", "#e8512a", "#b06ad6"]
sprinkle_mats = [bp.material(f"Spr{i}", c, roughness=0.34) for i, c in enumerate(sprinkle_cols)]

MAJOR, MINOR = 1.0, 0.42

# --- dough torus ---------------------------------------------------------- #
bpy.ops.mesh.primitive_torus_add(major_radius=MAJOR, minor_radius=MINOR,
                                 major_segments=64, minor_segments=32)
dough = bpy.context.object
dough.name = "Dough"
dough.data.materials.append(dough_m)
lumps = bpy.data.textures.new("lumps", type='CLOUDS')
lumps.noise_scale = 0.35
dm = dough.modifiers.new("Lumps", 'DISPLACE')
dm.texture = lumps; dm.strength = 0.035; dm.texture_coords = 'LOCAL'
bp.subsurf(dough, levels=2)
bp.shade_smooth(dough, auto_angle=bp.R(60))

# --- chocolate icing (copy of base torus, wavy drip cut, raised) ---------- #
icing = bpy.data.objects.new("Icing", dough.data.copy())
bpy.context.collection.objects.link(icing)
icing.data.materials.clear(); icing.data.materials.append(choc_m)
bm = bmesh.new(); bm.from_mesh(icing.data)
phase = random.uniform(0, 6.28)
todel = []
for f in bm.faces:
    c = f.calc_center_median()
    theta = math.atan2(c.y, c.x)
    drip = -0.02 - 0.17 * (0.5 + 0.5 * math.sin(9 * theta + phase))
    if c.z < drip:
        todel.append(f)
bmesh.ops.delete(bm, geom=todel, context='FACES')
for v in bm.verts:
    v.co.z += 0.06                      # lift the icing onto the dough
bm.to_mesh(icing.data); bm.free()
bp.solidify(icing, thickness=0.03)
bp.subsurf(icing, levels=2)
bp.shade_smooth(icing, auto_angle=bp.R(55))

# --- sprinkles scattered on the icing top --------------------------------- #
sprinkles = []
for i in range(80):
    theta = random.uniform(0, 2 * math.pi)
    phi = random.uniform(math.radians(38), math.radians(132))
    r = MINOR + 0.02
    x = (MAJOR + r * math.cos(phi)) * math.cos(theta)
    y = (MAJOR + r * math.cos(phi)) * math.sin(theta)
    z = 0.06 + r * math.sin(phi)
    s = bp.cylinder(f"Spr{i}", radius=0.014, depth=0.08, verts=6,
                    location=(x, y, z), mat=random.choice(sprinkle_mats))
    s.rotation_euler = (random.uniform(0, math.pi), random.uniform(0, math.pi),
                        random.uniform(0, math.pi))
    bp.apply_transforms(s)
    bp.shade_smooth(s)
    sprinkles.append(s)
sprink = bp.join(sprinkles, name="Sprinkles")

# --- present (Cycles, appetizing close-up) -------------------------------- #
allobs = [dough, icing, sprink]
soft.studio_backdrop(light_strength=1.0, bg_top="#f3efe8", bg_bottom="#d8cdbb")
soft.soft_key(energy=350); soft.soft_rim(energy=190)
ground = bp.add_ground(color="#e7ddcc"); ground.location.z = -MINOR - 0.04
bp.add_camera()
real.render_views(allobs, "donut", res=1000, samples=200,
                  views=[("hero", 35, 18), ("top", 25, 60)], margin=1.3,
                  dof_fstop=4.0, photographic=True)
print("::ASSET:: Donut tris =", bp.tri_count(allobs))
bp.export_glb(allobs, "chocolate_donut")
bp.save_blend("chocolate_donut")
print("DONE donut")
