"""Refined realistic shotgun — shaped stock (curved comb + pistol grip),
weathered blued steel (edge-wear + roughness variation + scratches), plus
loose shells, a side-saddle, and a sling. Cycles + HDRI."""
import sys, os, math
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import bp_common as bp
import bp_soft as soft
import bp_real as real
from bp_common import hexcol

bp.reset_scene()


# --- materials ------------------------------------------------------------ #
def weathered_steel(name):
    """Blued steel with pointiness-driven edge wear + roughness variation + scratches."""
    m = bp.material(name, "#20222a", roughness=0.18, metallic=1.0)
    nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    wear = nt.nodes.new("ShaderNodeValToRGB")
    wear.color_ramp.elements[0].position = 0.42
    wear.color_ramp.elements[1].position = 0.60
    wear.color_ramp.elements[0].color = hexcol("#1e2028")   # blued (flat areas)
    wear.color_ramp.elements[1].color = hexcol("#9ea1a6")   # bare worn steel (edges)
    nt.links.new(geo.outputs["Pointiness"], wear.inputs["Fac"])
    nt.links.new(wear.outputs["Color"], b.inputs["Base Color"])
    # roughness variation
    rn = nt.nodes.new("ShaderNodeTexNoise"); rn.inputs["Scale"].default_value = 22
    rr = nt.nodes.new("ShaderNodeValToRGB")
    rr.color_ramp.elements[0].color = (0.12, 0.12, 0.12, 1)
    rr.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1)
    nt.links.new(rn.outputs["Fac"], rr.inputs["Fac"])
    nt.links.new(rr.outputs["Color"], b.inputs["Roughness"])
    # fine scratches (bump)
    sc = nt.nodes.new("ShaderNodeTexNoise")
    sc.inputs["Scale"].default_value = 260; sc.inputs["Detail"].default_value = 2
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06; bump.inputs["Distance"].default_value = 0.0008
    nt.links.new(sc.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def walnut(name):
    m = bp.material(name, "#5b3318", roughness=0.32)
    nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 1, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 2.4; wave.inputs["Distortion"].default_value = 3.0
    wave.inputs["Detail"].default_value = 2.0
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexcol("#1f110709"[:7])
    ramp.color_ramp.elements[1].color = hexcol("#44291699"[:7])   # dark walnut, subtle
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Coat Weight"].default_value = 0.28; b.inputs["Coat Roughness"].default_value = 0.18
    return m


steel = weathered_steel("Steel")
dark = bp.material("DarkMetal", "#0f1115", roughness=0.45, metallic=0.85)
poly = bp.material("Poly", "#141416", roughness=0.6)
brass = bp.material("Brass", "#caa23c", roughness=0.28, metallic=1.0)
hull = bp.material("Hull", "#b42a26", roughness=0.45)
wood = walnut("Walnut")


def xcyl(name, r, length, center, mat, verts=28):
    c = bp.cylinder(name, radius=r, depth=length, verts=verts, mat=mat)
    c.rotation_euler = (0, bp.R(90), 0); bp.apply_transforms(c); c.location = center
    return c


# --- barrel / receiver / mag / forend (the metal body) -------------------- #
body = []
body.append(bp.cube("Receiver", size=(0.18, 0.052, 0.072), location=(0.05, 0, 0), mat=steel))
body.append(xcyl("Barrel", 0.018, 0.72, (-0.40, 0, 0.014), steel))
body.append(bp.cube("Rib", size=(0.66, 0.012, 0.007), location=(-0.40, 0, 0.034), mat=steel))
body.append(xcyl("Bore", 0.013, 0.06, (-0.745, 0, 0.014), dark))
body.append(bp.uvsphere("Sight", radius=0.005, u=10, v=8, location=(-0.73, 0, 0.041), mat=brass))
body.append(xcyl("MagTube", 0.013, 0.52, (-0.31, 0, -0.022), steel))
body.append(xcyl("MagCap", 0.0145, 0.025, (-0.565, 0, -0.022), steel))
body.append(bp.cube("EjectPort", size=(0.075, 0.006, 0.03), location=(0.04, 0.027, 0.012), mat=dark))
bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.004, location=(0.075, 0, -0.052))
tg = bpy.context.object; tg.name = "TriggerGuard"; tg.rotation_euler = (bp.R(90), 0, 0)
bp.apply_transforms(tg); tg.data.materials.append(steel); body.append(tg)
body.append(bp.cube("Trigger", size=(0.008, 0.006, 0.028), location=(0.078, 0, -0.046), mat=dark))
gunbody = bp.join(body, name="GunBody")
bp.bevel(gunbody, width=0.0022, segments=2, angle=bp.R(40))
bp.shade_smooth(gunbody, auto_angle=bp.R(34))

# forend (walnut) with grooves
fore_parts = [bp.cube("Forend", size=(0.17, 0.05, 0.052), location=(-0.36, 0, -0.022), mat=wood)]
for i in range(6):
    fore_parts.append(bp.cube("Groove", size=(0.006, 0.052, 0.054), location=(-0.42 + i * 0.022, 0, -0.022), mat=dark))
forend = bp.join(fore_parts, name="Forend")
bp.bevel(forend, width=0.003, segments=2); bp.shade_smooth(forend, auto_angle=bp.R(40))

# --- shaped stock (curved comb + pistol grip) via extruded profile -------- #
profile = [
    (0.130, 0.030), (0.30, 0.052), (0.45, 0.058), (0.555, 0.050),
    (0.560, -0.030), (0.545, -0.110), (0.42, -0.090), (0.305, -0.072),
    (0.240, -0.140), (0.178, -0.156), (0.150, -0.108), (0.140, -0.048), (0.132, 0.002),
]
bm = bmesh.new(); w = 0.026
front = [bm.verts.new((x, -w, z)) for (x, z) in profile]
back = [bm.verts.new((x, w, z)) for (x, z) in profile]
bm.faces.new(front); bm.faces.new(list(reversed(back)))
n = len(profile)
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((front[i], front[j], back[j], back[i]))
sme = bpy.data.meshes.new("Stock"); bm.to_mesh(sme); bm.free()
stock = bpy.data.objects.new("Stock", sme); bpy.context.collection.objects.link(stock)
stock.data.materials.append(wood)
bp.bevel(stock, width=0.012, segments=3, angle=bp.R(50))
bp.subsurf(stock, levels=1)
bp.shade_smooth(stock, auto_angle=bp.R(55))
butt = bp.cube("ButtPad", size=(0.02, 0.056, 0.16), location=(0.565, 0, -0.03), mat=poly)
bp.bevel(butt, width=0.006, segments=2); bp.shade_smooth(butt)

# --- shotgun shell (reusable) --------------------------------------------- #
def make_shell(name):
    base = bp.cylinder(name + "_b", radius=0.0118, depth=0.021, verts=18, mat=brass)
    base.location = (0, 0, 0.0105)
    hl = bp.cylinder(name + "_h", radius=0.0109, depth=0.056, verts=18, mat=hull)
    hl.location = (0, 0, 0.048)
    sh = bp.join([base, hl], name=name)
    bp.bevel(sh, width=0.0015, segments=1); bp.shade_smooth(sh, auto_angle=bp.R(40))
    return sh   # along +Z, base at 0, tip ~0.076

details = []
# side-saddle: plate + 4 shells on the left (-Y) of the receiver
plate = bp.cube("SideSaddle", size=(0.10, 0.005, 0.066), location=(0.045, -0.032, 0.0), mat=poly)
bp.bevel(plate, width=0.003, segments=1); bp.shade_smooth(plate); details.append(plate)
for i in range(4):
    s = make_shell(f"SS{i}")
    s.rotation_euler = (0, bp.R(90), 0); bp.apply_transforms(s)   # lay along X (brass at +X/back)
    s.location = (0.0, -0.04, -0.024 + i * 0.016)
    details.append(s)
# loose shells on the ground
import random
random.seed(4)
for i, (lx, ly) in enumerate([(-0.15, 0.16), (-0.05, 0.20), (0.08, 0.14)]):
    s = make_shell(f"Loose{i}")
    s.rotation_euler = (bp.R(90), 0, bp.R(random.uniform(-40, 60)))   # lying flat
    bp.apply_transforms(s)
    s.location = (lx, ly, -0.108)
    details.append(s)

# --- sling: a drooping strap from front swivel to rear swivel -------------- #
def build_sling():
    a = (-0.60, 0.0, -0.05)      # front attach (under barrel)
    bft = (0.46, 0.0, -0.15)     # rear attach (bottom of stock)
    bm = bmesh.new(); segs = 22; width = 0.018
    rows = []
    for k in range(segs + 1):
        t = k / segs
        x = a[0] + (bft[0] - a[0]) * t
        z = a[2] + (bft[2] - a[2]) * t - 0.30 * math.sin(math.pi * t)   # droop
        y = 0.05 + 0.02 * math.sin(math.pi * t)
        rows.append((bm.verts.new((x, y - width, z)), bm.verts.new((x, y + width, z))))
    for k in range(segs):
        bm.faces.new((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]))
    me = bpy.data.meshes.new("Sling"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Sling", me); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(bp.material("SlingStrap", "#241a12", roughness=0.7))
    bp.solidify(ob, thickness=0.004); bp.shade_smooth(ob, auto_angle=bp.R(60))
    return ob
details.append(build_sling())

# --- present (Cycles + HDRI) ---------------------------------------------- #
allobs = [gunbody, forend, stock, butt] + details
soft.studio_backdrop(light_strength=1.0, bg_top="#e7e9ee", bg_bottom="#c2c6cd")
soft.soft_key(energy=420); soft.soft_rim(energy=240)
gnd = bp.add_ground(color="#cfd3da"); gnd.location.z = -0.115
bp.add_camera()
real.render_views(allobs, "shotgun2", res=1200, samples=220,
                  views=[("broadside", 9, 14), ("hero", 40, 26)], margin=1.1, dof_fstop=4.5)
print("::ASSET:: Shotgun2 tris =", bp.tri_count(allobs))
bp.export_glb(allobs, "shotgun_detailed")
bp.save_blend("shotgun_detailed")
print("DONE shotgun2")
