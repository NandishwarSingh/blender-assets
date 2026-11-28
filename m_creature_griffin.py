"""Creature pipeline demo — a GRIFFIN from a Skin-modifier edge skeleton.
Define joints + thickness -> Skin wraps a quad body -> Subsurf. Add beak/eyes.
(Feathers/fur via particles come next.) Front = -Y, +Z up. Phase 1: body."""
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import bp_common as bp
import bp_soft as soft
import bp_real as real

bp.reset_scene()

# --- build the edge skeleton (left + centre; Mirror makes the right) ------ #
bm = bmesh.new()
vref, vidx = {}, {}

def V(name, co):
    v = bm.verts.new(co)
    vref[name] = v
    vidx[name] = len(vidx)
    return v

def E(a, b):
    bm.edges.new((vref[a], vref[b]))

# spine (front chest -Y -> back hips +Y)
V("chest", (0, -0.45, 0.62)); V("mid", (0, 0.05, 0.60)); V("hip", (0, 0.48, 0.55))
E("chest", "mid"); E("mid", "hip")
# neck + head (up & forward)
V("neck1", (0, -0.70, 0.80)); V("neck2", (0, -0.84, 1.00)); V("head", (0, -0.93, 1.10))
E("chest", "neck1"); E("neck1", "neck2"); E("neck2", "head")
# tail (lion, curving up at the back)
V("tail1", (0, 0.66, 0.58)); V("tail2", (0, 0.90, 0.66)); V("tail3", (0, 1.05, 0.78))
E("hip", "tail1"); E("tail1", "tail2"); E("tail2", "tail3")
# front leg (left) — eagle
V("flh", (-0.20, -0.42, 0.52)); V("flk", (-0.23, -0.47, 0.27)); V("flf", (-0.25, -0.55, 0.02))
E("chest", "flh"); E("flh", "flk"); E("flk", "flf")
# back leg (left) — lion
V("blh", (-0.20, 0.45, 0.50)); V("blk", (-0.24, 0.50, 0.25)); V("blf", (-0.26, 0.54, 0.02))
E("hip", "blh"); E("blh", "blk"); E("blk", "blf")
# wing (left) — bones; feathers added later
V("wb", (-0.16, -0.22, 0.80)); V("wm", (-0.62, -0.10, 1.10)); V("wt", (-1.05, 0.10, 1.18))
E("neck1", "wb"); E("wb", "wm"); E("wm", "wt")

me = bpy.data.meshes.new("Griffin")
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new("Griffin", me)
bpy.context.collection.objects.link(ob)

# --- modifiers: Mirror -> Skin (with per-joint radii) -> Subsurf ---------- #
radii = {
    "chest": 0.24, "mid": 0.27, "hip": 0.23,
    "neck1": 0.15, "neck2": 0.12, "head": 0.15,
    "tail1": 0.07, "tail2": 0.05, "tail3": 0.07,
    "flh": 0.11, "flk": 0.08, "flf": 0.10,
    "blh": 0.13, "blk": 0.10, "blf": 0.11,
    "wb": 0.09, "wm": 0.06, "wt": 0.03,
}
mir = ob.modifiers.new("Mirror", 'MIRROR')
mir.use_axis = (True, False, False)
mir.use_clip = True
skin = ob.modifiers.new("Skin", 'SKIN')   # creates the skin_vertices data layer
sv = me.skin_vertices[0].data
for name, r in radii.items():
    sv[vidx[name]].radius = (r, r)
sv[vidx["mid"]].use_root = True
sub = ob.modifiers.new("Subsurf", 'SUBSURF')
sub.levels = 2
sub.render_levels = 2

bp.shade_smooth(ob, auto_angle=bp.R(60))

hide = soft.soft_material("Hide", "#b8915a", roughness=0.55, sss=0.15)
ob.data.materials.append(hide)

# --- beak + eyes ---------------------------------------------------------- #
beak = bp.cone("Beak", r1=0.07, r2=0.0, depth=0.22, verts=10,
               location=(0, -1.05, 1.06), mat=bp.material("Beak", "#e0a93a", roughness=0.3))
beak.rotation_euler = (bp.R(100), 0, 0)
bp.apply_transforms(beak)
eyemat = bp.material("Eye", "#1a1410", roughness=0.15)
eyemat.node_tree.nodes.get("Principled BSDF").inputs["Coat Weight"].default_value = 1.0
eyes = []
for sx in (-1, 1):
    e = bp.uvsphere("Eye", radius=0.045, u=16, v=12, location=(sx * 0.085, -1.0, 1.16), mat=eyemat)
    bp.shade_smooth(e); eyes.append(e)

allobs = [ob, beak] + eyes
soft.studio_backdrop(light_strength=0.95, bg_top="#eceef2", bg_bottom="#cdd2da")
soft.soft_key(energy=400); soft.soft_rim(energy=240)
bp.add_ground(color="#d6dade")
bp.add_camera()
real.render_views(allobs, "griffin", res=950, samples=120,
                  views=[("hero", 38, 12), ("side", 92, 8)], margin=1.3)
print("::ASSET:: Griffin tris =", bp.tri_count([ob]))
print("DONE griffin")
