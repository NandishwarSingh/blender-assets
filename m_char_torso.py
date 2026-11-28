"""Stylized muscular torso — built from METABALLS (blend into smooth muscle
masses), converted to mesh. Phase 1: form only, to check the anatomy reads.
Front = -Y (toward camera)."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bpy
import bp_common as bp
import bp_soft as soft
import bp_real as real

bp.reset_scene()

mball = bpy.data.metaballs.new("Torso")
mball.resolution = 0.05
mball.render_resolution = 0.04
mball.threshold = 0.8
mb = bpy.data.objects.new("TorsoMB", mball)
bpy.context.collection.objects.link(mb)


def el(etype, co, radius, stiffness=2.0, size=(1, 1, 1), negative=False):
    e = mball.elements.new()
    e.type = etype
    e.co = co
    e.radius = radius
    e.stiffness = stiffness
    if etype in ('ELLIPSOID', 'CAPSULE', 'CUBE', 'PLANE'):
        e.size_x, e.size_y, e.size_z = size
    e.use_negative = negative


# --- core trunk (ribcage -> waist), front = -Y ---------------------------- #
el('ELLIPSOID', (0, 0, 0.95), 1.1, 2.0, size=(0.42, 0.30, 0.55))   # chest/ribcage
el('ELLIPSOID', (0, 0.02, 0.45), 1.0, 2.0, size=(0.34, 0.26, 0.40))  # abdomen
el('ELLIPSOID', (0, 0.06, 0.12), 0.9, 2.0, size=(0.30, 0.24, 0.22))  # waist/hips

# --- pecs (front, upper) -------------------------------------------------- #
for sx in (-1, 1):
    el('ELLIPSOID', (sx * 0.20, -0.16, 1.12), 0.7, 3.0, size=(0.22, 0.16, 0.16))

# --- shoulders / deltoids ------------------------------------------------- #
for sx in (-1, 1):
    el('BALL', (sx * 0.46, 0.0, 1.22), 0.62, 3.0)

# --- upper arms (biceps) -------------------------------------------------- #
for sx in (-1, 1):
    el('ELLIPSOID', (sx * 0.54, 0.0, 0.82), 0.55, 3.0, size=(0.16, 0.16, 0.34))

# --- abs (six-pack: two columns) ------------------------------------------ #
for sx in (-1, 1):
    for z in (0.40, 0.58, 0.76):
        el('BALL', (sx * 0.11, -0.20, z), 0.34, 5.0)

# --- obliques ------------------------------------------------------------- #
for sx in (-1, 1):
    el('ELLIPSOID', (sx * 0.28, -0.05, 0.45), 0.5, 3.0, size=(0.14, 0.16, 0.26))

# --- traps + neck --------------------------------------------------------- #
el('ELLIPSOID', (0, 0.10, 1.34), 0.6, 3.0, size=(0.34, 0.18, 0.14))   # traps
el('CAPSULE', (0, 0.02, 1.5), 0.5, 3.0, size=(0.02, 0.02, 0.12))      # neck

# --- convert to mesh ------------------------------------------------------ #
bp.sel(mb)
bpy.ops.object.convert(target='MESH')
torso = bpy.context.object
torso.name = "Torso"
bp.shade_smooth(torso, auto_angle=bp.R(60))
bp.set_origin_bottom(torso)

skin = soft.soft_material("Skin", "#c1846a", roughness=0.45, sss=0.25,
                          sss_radius=(0.9, 0.4, 0.25), sss_scale=0.15)
torso.data.materials.append(skin)

soft.studio_backdrop(light_strength=0.9, bg_top="#eceef2", bg_bottom="#cdd2da")
soft.soft_key(energy=380)
soft.soft_rim(energy=230)
bp.add_ground(color="#d6dade")
bp.add_camera()
real.render_views([torso], "torso_form", res=900, samples=120,
                  views=[("front", 0, 6), ("hero", 32, 8)], margin=1.3)
print("::ASSET:: Torso tris =", bp.tri_count([torso]))
print("DONE torso_form")
