"""Soft/Pixar nature kit — smooth subdivided forms, translucent SSS foliage,
glossy mushroom, soft studio light."""
import sys, os, random
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft

bp.reset_scene()
random.seed(7)

# --- materials (soft, organic SSS) ---------------------------------------- #
bark    = soft.soft_material("Bark",    "#74502d", roughness=0.6, sheen=0.2)
leaf    = soft.soft_material("Leaf",    "#5aa641", roughness=0.5, sss=0.5,
                             sss_radius=(0.3, 0.7, 0.25), sss_scale=0.25)
leaf_dk = soft.soft_material("LeafDk",  "#4a8f36", roughness=0.5, sss=0.45,
                             sss_radius=(0.3, 0.7, 0.25), sss_scale=0.22)
bushcol = soft.soft_material("Bush",    "#6cb84d", roughness=0.5, sss=0.5,
                             sss_radius=(0.3, 0.7, 0.25), sss_scale=0.25)
rockcol = soft.soft_material("Rock",    "#7c828b", roughness=0.65, sheen=0.15)
mcap    = soft.soft_material("MushCap", "#d8463c", roughness=0.32, coat=0.35, sss=0.5,
                             sss_radius=(0.6, 0.2, 0.2), sss_scale=0.25)
mstem   = soft.soft_material("MushStem","#f0e6d2", roughness=0.5, sss=0.4,
                             sss_radius=(0.5, 0.4, 0.3), sss_scale=0.2)
mspot   = soft.soft_material("MushSpot","#f6f1e6", roughness=0.4, coat=0.2)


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
    trunk = bp.cone("Trunk", r1=0.17, r2=0.12, depth=1.5, verts=12, location=(0, 0, 0.75), mat=bark)
    blobs = []
    for i, (x, y, z, r, m) in enumerate([(0, 0, 1.9, 0.52, leaf), (-0.26, 0.16, 1.66, 0.37, leaf_dk),
                                         (0.28, -0.12, 1.7, 0.35, leaf_dk), (0.06, -0.05, 2.18, 0.32, leaf)]):
        b = bp.ico(f"Leaf{i}", radius=r, subdiv=1, location=(x, y, z), mat=m)
        jitter(b, r * 0.1)
        blobs.append(b)
    t = bp.join([trunk] + blobs, name="Tree_Oak")
    soft.smooth_organic(t, subdiv=2)
    bp.set_origin_bottom(t)
    return t


def build_rock():
    r = bp.ico("Rock", radius=0.5, subdiv=1, mat=rockcol)
    r.scale = (1.15, 0.9, 0.78); bp.apply_transforms(r)
    jitter(r, 0.12, flatten=True)
    soft.smooth_organic(r, subdiv=2)
    bp.set_origin_bottom(r)
    return r


def build_bush():
    parts = []
    for i, (x, y, z, rr) in enumerate([(0, 0, 0.28, 0.3), (-0.22, 0.05, 0.22, 0.22),
                                       (0.2, -0.06, 0.24, 0.2), (0.02, 0.18, 0.2, 0.18)]):
        b = bp.ico(f"BushLobe{i}", radius=rr, subdiv=1, location=(x, y, z), mat=bushcol)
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


tree = build_tree()
rock = build_rock()
bush = build_bush()
mush_big = build_mushroom("Mushroom_Big", scale=1.25)
mush_sm = build_mushroom("Mushroom_Small", scale=0.82)

for ob, nm in [(tree, "nature_tree_soft"), (rock, "nature_rock_soft"),
               (bush, "nature_bush_soft"), (mush_big, "nature_mushroom_soft")]:
    bp.export_glb([ob], nm)
bp.report([tree], "Tree(soft)"); bp.report([rock], "Rock(soft)")
bp.report([bush], "Bush(soft)"); bp.report([mush_big], "Mushroom(soft)")

allobs = [tree, rock, bush, mush_big, mush_sm]
soft.studio_backdrop(light_strength=1.0, bg_top="#eaf3ee", bg_bottom="#cee0d4")
soft.soft_key(energy=380)
soft.soft_rim(energy=210)
bp.add_ground(color="#d6e3d3")
bp.add_camera()

for ob, nm in [(tree, "tree"), (rock, "rock"), (bush, "bush"), (mush_big, "mushroom")]:
    for o in allobs:
        o.hide_render = (o is not ob)
    soft.render_views([ob], f"nature_soft_{nm}", res=720, samples=128, views=[("hero", 35, 22)])
for o in allobs:
    o.hide_render = False

tree.location = (-1.3, 0.05, 0); bush.location = (-0.25, 0.45, 0)
rock.location = (0.6, -0.15, 0); mush_big.location = (1.45, 0.3, 0); mush_sm.location = (1.8, -0.15, 0)
soft.render_views(allobs, "nature_soft", res=900, samples=160, views=[("hero", 35, 25)])

bp.export_glb(allobs, "nature_kit_soft")
bp.save_blend("nature_kit_soft")
print("DONE nature_soft")
