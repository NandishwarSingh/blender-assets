"""Stylized low-poly nature kit — tree, rock, bush, mushrooms. Shared earthy palette."""
import sys, os, random
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bmesh
from mathutils import Vector

bp.reset_scene()
random.seed(7)

# --- shared palette ------------------------------------------------------- #
bark     = bp.material("Bark",    "#6e4b2a", roughness=0.75)
leaf     = bp.material("Leaf",    "#5a9e3f", roughness=0.7)
leaf_dk  = bp.material("LeafDk",  "#4a8533", roughness=0.7)
bushcol  = bp.material("Bush",    "#6cae4a", roughness=0.7)
rockcol  = bp.material("Rock",    "#6b727a", roughness=0.85)
mcap     = bp.material("MushCap", "#d2433a", roughness=0.55)
mstem    = bp.material("MushStem","#efe4cf", roughness=0.6)
mspot    = bp.material("MushSpot","#f5efe2", roughness=0.55)


def jitter_verts(obj, amount, flatten_bottom=True):
    """Random per-vertex displacement for organic rock/blob shapes."""
    me = obj.data
    for v in me.vertices:
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1),
                    random.uniform(-1, 1))) * amount
        v.co += d
    if flatten_bottom:
        for v in me.vertices:
            if v.co.z < 0:
                v.co.z *= 0.35


# --- TREE ----------------------------------------------------------------- #
def build_tree():
    trunk = bp.cone("Trunk", r1=0.17, r2=0.12, depth=1.5, verts=8,
                    location=(0, 0, 0.75), mat=bark)
    bp.shade_smooth(trunk, auto_angle=bp.R(45))
    blobs = []
    canopy = [(0.0, 0.0, 1.9, 0.52, leaf),
              (-0.26, 0.16, 1.66, 0.37, leaf_dk),
              (0.28, -0.12, 1.7, 0.35, leaf_dk),
              (0.06, -0.05, 2.18, 0.32, leaf)]
    for i, (x, y, z, r, m) in enumerate(canopy):
        b = bp.ico(f"Leaf{i}", radius=r, subdiv=1, location=(x, y, z), mat=m)
        jitter_verts(b, r * 0.12, flatten_bottom=False)
        bp.shade_flat(b)
        blobs.append(b)
    tree = bp.join([trunk] + blobs, name="Tree_Oak")
    bp.set_origin_bottom(tree)
    return tree


# --- ROCK ----------------------------------------------------------------- #
def build_rock():
    r = bp.ico("Rock", radius=0.5, subdiv=1, mat=rockcol)
    # squash + irregular scale, then jitter for a faceted boulder
    r.scale = (1.15, 0.9, 0.78)
    bp.apply_transforms(r)
    jitter_verts(r, 0.12, flatten_bottom=True)
    bp.shade_flat(r)
    bp.set_origin_bottom(r)
    return r


# --- BUSH ----------------------------------------------------------------- #
def build_bush():
    lobes = [(0.0, 0.0, 0.28, 0.30), (-0.22, 0.05, 0.22, 0.22),
             (0.20, -0.06, 0.24, 0.20), (0.02, 0.18, 0.20, 0.18)]
    parts = []
    for i, (x, y, z, rr) in enumerate(lobes):
        b = bp.ico(f"BushLobe{i}", radius=rr, subdiv=1, location=(x, y, z),
                   mat=bushcol)
        jitter_verts(b, rr * 0.14, flatten_bottom=False)
        bp.shade_flat(b)
        parts.append(b)
    bush = bp.join(parts, name="Bush")
    bp.set_origin_bottom(bush)
    return bush


# --- MUSHROOM ------------------------------------------------------------- #
def build_mushroom(name, scale=1.0, spots=True):
    stem = bp.cone(f"{name}_Stem", r1=0.11, r2=0.085, depth=0.5, verts=10,
                   location=(0, 0, 0.25), mat=mstem)
    bp.shade_smooth(stem, auto_angle=bp.R(50))
    cap = bp.ico(f"{name}_Cap", radius=0.26, subdiv=2, location=(0, 0, 0.5),
                 mat=mcap)
    cap.scale = (1.0, 1.0, 0.62)
    bp.apply_transforms(cap)
    # trim cap underside flat
    for v in cap.data.vertices:
        if v.co.z < -0.02:
            v.co.z = -0.02
    bp.shade_smooth(cap, auto_angle=bp.R(60))
    parts = [stem, cap]
    if spots:
        for sx, sy, sz, sr in [(0.10, 0.05, 0.625, 0.055), (-0.09, 0.07, 0.625, 0.05),
                               (0.03, -0.11, 0.625, 0.05), (0.0, 0.0, 0.665, 0.05)]:
            sp = bp.ico(f"{name}_Spot", radius=sr, subdiv=1,
                        location=(sx, sy, sz), mat=mspot)
            sp.scale = (1, 1, 0.4)
            bp.apply_transforms(sp)
            parts.append(sp)
    m = bp.join(parts, name=name)
    m.scale = (scale, scale, scale)
    bp.apply_transforms(m)
    bp.set_origin_bottom(m)
    return m


tree = build_tree()
rock = build_rock()
bush = build_bush()
mush_big = build_mushroom("Mushroom_Big", scale=1.25)
mush_sm = build_mushroom("Mushroom_Small", scale=0.82)

# --- export each individually (at origin) --------------------------------- #
for ob, nm in [(tree, "nature_tree"), (rock, "nature_rock"), (bush, "nature_bush"),
               (mush_big, "nature_mushroom")]:
    bp.export_glb([ob], nm)

bp.report([tree], "Tree_Oak")
bp.report([rock], "Rock")
bp.report([bush], "Bush")
bp.report([mush_big], "Mushroom")

allobs = [tree, rock, bush, mush_big, mush_sm]

bp.studio_world(top="#eaf2e8", bottom="#b6c7ac", strength=0.8)
bp.key_fill_rim()
bp.add_ground(color="#aebf9c")
bp.add_camera()

# --- per-asset closeups for review (hide the others) ---------------------- #
for ob, nm in [(tree, "tree"), (rock, "rock"), (bush, "bush"), (mush_big, "mushroom")]:
    for o in allobs:
        o.hide_render = (o is not ob)
    bp.render_views([ob], f"nature_{nm}", res=512, samples=48,
                    views=[("hero", 35, 22)])
for o in allobs:
    o.hide_render = False

# --- arrange for group render (tight cluster so each asset reads big) ----- #
tree.location = (-1.3, 0.05, 0)
bush.location = (-0.25, 0.45, 0)
rock.location = (0.6, -0.15, 0)
mush_big.location = (1.45, 0.3, 0)
mush_sm.location = (1.8, -0.15, 0)
bp.render_views(allobs, "nature", res=720, samples=64,
                views=[("hero", 35, 25), ("front", 0, 14)])

# --- combined kit GLB ----------------------------------------------------- #
bp.export_glb(allobs, "nature_kit")
bp.save_blend("nature_kit")
print("DONE nature")
