"""Photoreal-ish nature kit — Cycles, real rock + bark textures, mottled SSS
foliage, glossy mushroom. (Foliage is the honest limit of procedural realism.)"""
import sys, os, random
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft
import bp_real as real
from bp_common import hexcol

bp.reset_scene()
random.seed(7)
TEX = bp.TEX


def varied(name, c1, c2, rough=0.55, sss=0.4, sss_rad=(0.3, 0.7, 0.25), scale=8.0):
    m = bp.material(name, c1, roughness=rough)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexcol(c2)
    ramp.color_ramp.elements[1].color = hexcol(c1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = sss_rad
    if "Subsurface Scale" in b.inputs:
        b.inputs["Subsurface Scale"].default_value = 0.2
    return m


bark = real.pbr("Bark", color=os.path.join(TEX, "bark_color.jpg"),
                rough=os.path.join(TEX, "bark_rough.jpg"),
                normal=os.path.join(TEX, "bark_normal.png"), tiling=1.6, normal_strength=1.3)
rockm = real.pbr("Rock", color=os.path.join(TEX, "rock_color.jpg"),
                 rough=os.path.join(TEX, "rock_rough.jpg"),
                 normal=os.path.join(TEX, "rock_normal.png"), tiling=1.4, normal_strength=1.4)
leaf = varied("Leaf", "#6bb048", "#3f7d2e")
bushm = varied("Bush", "#74bb50", "#4a8a36")
mcap = bp.material("MushCap", "#cf3f36", roughness=0.28)
_mc = mcap.node_tree.nodes.get("Principled BSDF")
_mc.inputs["Coat Weight"].default_value = 0.4
_mc.inputs["Subsurface Weight"].default_value = 0.4
_mc.inputs["Subsurface Radius"].default_value = (0.6, 0.2, 0.2)
mstem = varied("MushStem", "#efe5d0", "#dccab0", rough=0.5, sss=0.4, sss_rad=(0.5, 0.4, 0.3), scale=12)
mspot = bp.material("MushSpot", "#f6f1e6", roughness=0.4)


def jitter(obj, amount, flatten=False):
    for v in obj.data.vertices:
        v.co.x += random.uniform(-1, 1) * amount
        v.co.y += random.uniform(-1, 1) * amount
        v.co.z += random.uniform(-1, 1) * amount
    if flatten:
        for v in obj.data.vertices:
            if v.co.z < 0:
                v.co.z *= 0.35


def build_tree():
    trunk = bp.cone("Trunk", r1=0.18, r2=0.13, depth=1.5, verts=14, location=(0, 0, 0.75), mat=bark)
    bp.uv_smart_project(trunk)
    blobs = []
    for i, (x, y, z, r, m) in enumerate([(0, 0, 1.9, 0.54, leaf), (-0.27, 0.16, 1.66, 0.39, leaf),
                                         (0.29, -0.12, 1.7, 0.37, leaf), (0.06, -0.05, 2.2, 0.34, leaf)]):
        b = bp.ico(f"Leaf{i}", radius=r, subdiv=1, location=(x, y, z), mat=m)
        jitter(b, r * 0.1)
        blobs.append(b)
    t = bp.join([trunk] + blobs, name="Tree_Oak")
    soft.smooth_organic(t, subdiv=2)
    bp.set_origin_bottom(t)
    return t


def build_rock():
    r = bp.ico("Rock", radius=0.5, subdiv=2, mat=rockm)
    r.scale = (1.15, 0.9, 0.78); bp.apply_transforms(r)
    jitter(r, 0.1, flatten=True)
    bp.uv_smart_project(r)
    soft.smooth_organic(r, subdiv=1)
    bp.set_origin_bottom(r)
    return r


def build_bush():
    parts = []
    for i, (x, y, z, rr) in enumerate([(0, 0, 0.28, 0.3), (-0.22, 0.05, 0.22, 0.22),
                                       (0.2, -0.06, 0.24, 0.2), (0.02, 0.18, 0.2, 0.18)]):
        b = bp.ico(f"BushLobe{i}", radius=rr, subdiv=1, location=(x, y, z), mat=bushm)
        jitter(b, rr * 0.12)
        parts.append(b)
    bush = bp.join(parts, name="Bush")
    soft.smooth_organic(bush, subdiv=2)
    bp.set_origin_bottom(bush)
    return bush


def build_mushroom(name, scale=1.0):
    stem = bp.cone(f"{name}_Stem", r1=0.11, r2=0.085, depth=0.5, verts=16, location=(0, 0, 0.25), mat=mstem)
    cap = bp.ico(f"{name}_Cap", radius=0.26, subdiv=2, location=(0, 0, 0.5), mat=mcap)
    cap.scale = (1, 1, 0.62); bp.apply_transforms(cap)
    for v in cap.data.vertices:
        if v.co.z < -0.02:
            v.co.z = -0.02
    parts = [stem, cap]
    for sx, sy, sz, sr in [(0.10, 0.05, 0.625, 0.055), (-0.09, 0.07, 0.625, 0.05),
                           (0.03, -0.11, 0.625, 0.05), (0.0, 0.0, 0.665, 0.05)]:
        sp = bp.ico(f"{name}_Spot", radius=sr, subdiv=1, location=(sx, sy, sz), mat=mspot)
        sp.scale = (1, 1, 0.4); bp.apply_transforms(sp)
        parts.append(sp)
    m = bp.join(parts, name=name)
    soft.smooth_organic(m, subdiv=2)
    m.scale = (scale, scale, scale); bp.apply_transforms(m)
    bp.set_origin_bottom(m)
    return m


tree = build_tree(); rock = build_rock(); bush = build_bush()
mush_big = build_mushroom("Mushroom_Big", scale=1.25); mush_sm = build_mushroom("Mushroom_Small", scale=0.82)

for ob, nm in [(tree, "nature_tree_real"), (rock, "nature_rock_real"),
               (bush, "nature_bush_real"), (mush_big, "nature_mushroom_real")]:
    bp.export_glb([ob], nm)
bp.report([rock], "Rock(real)"); bp.report([mush_big], "Mushroom(real)")

allobs = [tree, rock, bush, mush_big, mush_sm]
soft.studio_backdrop(light_strength=1.0, bg_top="#e8f0e6", bg_bottom="#c8dcc6")
soft.soft_key(energy=360); soft.soft_rim(energy=200)
bp.add_ground(color="#cfdcc8")
bp.add_camera()
for ob, nm in [(rock, "rock"), (mush_big, "mushroom"), (tree, "tree")]:
    for o in allobs:
        o.hide_render = (o is not ob)
    real.render_views([ob], f"nature_real_{nm}", res=800, samples=160, views=[("hero", 35, 22)])
for o in allobs:
    o.hide_render = False
tree.location = (-1.3, 0.05, 0); bush.location = (-0.25, 0.45, 0)
rock.location = (0.6, -0.15, 0); mush_big.location = (1.45, 0.3, 0); mush_sm.location = (1.8, -0.15, 0)
real.render_views(allobs, "nature_real", res=1000, samples=180, views=[("hero", 35, 25)])

bp.export_glb(allobs, "nature_kit_real")
bp.save_blend("nature_kit_real")
print("DONE nature_real")
