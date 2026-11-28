"""Realistic pump-action shotgun — blued steel + walnut. Hard-surface primitives,
bevels, Cycles + HDRI. Length along X, muzzle at -X, stock at +X."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bpy
import bp_common as bp
import bp_soft as soft
import bp_real as real
from bp_common import hexcol

bp.reset_scene()

# --- materials ------------------------------------------------------------ #
steel = bp.material("BluedSteel", "#20222a", roughness=0.16, metallic=1.0)
dark = bp.material("DarkMetal", "#101216", roughness=0.4, metallic=0.9)
poly = bp.material("ButtPad", "#141416", roughness=0.6)
brass = bp.material("Brass", "#c89a3a", roughness=0.3, metallic=1.0)


def walnut(name):
    m = bp.material(name, "#5b3318", roughness=0.33)
    nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 2.2
    wave.inputs["Distortion"].default_value = 6.0
    wave.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexcol("#3a1f0c")
    ramp.color_ramp.elements[1].color = hexcol("#6e4322")
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.16
    return m

wood = walnut("Walnut")


def xcyl(name, r, length, center, mat, verts=28):
    c = bp.cylinder(name, radius=r, depth=length, verts=verts, mat=mat)
    c.rotation_euler = (0, bp.R(90), 0)
    bp.apply_transforms(c)
    c.location = center
    return c


parts = []
# receiver
parts.append(bp.cube("Receiver", size=(0.18, 0.052, 0.072), location=(0.05, 0, 0), mat=steel))
# barrel + vent rib + muzzle bore
parts.append(xcyl("Barrel", 0.017, 0.72, (-0.40, 0, 0.014), steel))
parts.append(bp.cube("Rib", size=(0.66, 0.012, 0.007), location=(-0.40, 0, 0.033), mat=steel))
parts.append(xcyl("Bore", 0.012, 0.06, (-0.745, 0, 0.014), dark))
parts.append(bp.uvsphere("Sight", radius=0.005, u=10, v=8, location=(-0.73, 0, 0.04), mat=brass))
# magazine tube + cap
parts.append(xcyl("MagTube", 0.013, 0.52, (-0.31, 0, -0.022), steel))
parts.append(xcyl("MagCap", 0.0145, 0.025, (-0.565, 0, -0.022), steel))
# forend (pump) — walnut, with grip grooves
fore = bp.cube("Forend", size=(0.17, 0.05, 0.052), location=(-0.36, 0, -0.022), mat=wood)
parts.append(fore)
for i in range(6):
    parts.append(bp.cube("Groove", size=(0.006, 0.052, 0.054),
                          location=(-0.42 + i * 0.022, 0, -0.022), mat=dark))
# ejection port (dark inset on side)
parts.append(bp.cube("EjectPort", size=(0.075, 0.006, 0.03), location=(0.04, 0.027, 0.012), mat=dark))
# trigger guard (torus loop) + trigger
bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.004, location=(0.075, 0, -0.052))
tg = bpy.context.object; tg.name = "TriggerGuard"
tg.rotation_euler = (bp.R(90), 0, 0); bp.apply_transforms(tg)
tg.data.materials.append(steel); parts.append(tg)
trig = bp.cube("Trigger", size=(0.008, 0.006, 0.028), location=(0.078, 0, -0.046), mat=dark)
trig.rotation_euler = (0, bp.R(18), 0); bp.apply_transforms(trig); parts.append(trig)
# grip / wrist (walnut, angled down)
grip = bp.cube("Grip", size=(0.07, 0.046, 0.14), location=(0.17, 0, -0.06), mat=wood)
grip.rotation_euler = (0, bp.R(22), 0); bp.apply_transforms(grip); parts.append(grip)
# buttstock (walnut, slight drop) + butt pad
stock = bp.cube("Stock", size=(0.36, 0.05, 0.13), location=(0.34, 0, -0.018), mat=wood)
stock.rotation_euler = (0, bp.R(-7), 0); bp.apply_transforms(stock); parts.append(stock)
butt = bp.cube("ButtPad", size=(0.022, 0.052, 0.135), location=(0.525, 0, -0.05), mat=poly)
butt.rotation_euler = (0, bp.R(-7), 0); bp.apply_transforms(butt); parts.append(butt)

# --- assemble ------------------------------------------------------------- #
gun = bp.join(parts, name="Shotgun")
bp.bevel(gun, width=0.0025, segments=2, angle=bp.R(40))
bp.shade_smooth(gun, auto_angle=bp.R(34))

# --- present (Cycles + HDRI) ---------------------------------------------- #
soft.studio_backdrop(light_strength=1.0, bg_top="#e7e9ee", bg_bottom="#c2c6cd")
soft.soft_key(energy=400); soft.soft_rim(energy=230)
gnd = bp.add_ground(color="#d2d6dd"); gnd.location.z = -0.12
bp.add_camera()
real.render_views([gun], "shotgun", res=1200, samples=200,
                  views=[("broadside", 9, 12), ("hero", 38, 24)], margin=1.08, dof_fstop=5.0)
print("::ASSET:: Shotgun tris =", bp.tri_count([gun]))
bp.export_glb([gun], "shotgun")
bp.save_blend("shotgun")
print("DONE shotgun")
