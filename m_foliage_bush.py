"""Leafy bush — hundreds of scattered leaf instances (particle hair system),
not a solid blob. Proof of real foliage. Render-only (particles don't export to GLB)."""
import sys, os, math, random
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bp_common as bp
import bp_soft as soft
import bp_real as real
from bp_common import hexcol

bp.reset_scene()
random.seed(3)


def varied_leaf_mat(name, c1="#5ea83a", c2="#3c7a28"):
    m = bp.material(name, c1, roughness=0.45)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexcol(c2)
    ramp.color_ramp.elements[1].color = hexcol(c1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0.35
    b.inputs["Subsurface Radius"].default_value = (0.3, 0.7, 0.2)
    return m


leaf_mat = varied_leaf_mat("Leaf")
twig_mat = bp.material("Twig", "#3a5226", roughness=0.7)


def make_leaf(mat, length=0.13, width=0.052):
    """A small cupped leaf with a raised midrib, growing along +Z."""
    bm = bmesh.new()
    n = 6
    L, C, Rr = [], [], []
    for i in range(n + 1):
        t = i / n
        z = t * length
        w = width * math.sin(math.pi * t) ** 0.8
        cup = 0.016 * math.sin(math.pi * t)
        L.append(bm.verts.new((-w, cup, z)))
        Rr.append(bm.verts.new((w, cup, z)))
        C.append(bm.verts.new((0.0, cup + 0.008, z)))
    for i in range(n):
        bm.faces.new((L[i], L[i + 1], C[i + 1], C[i]))
        bm.faces.new((C[i], C[i + 1], Rr[i + 1], Rr[i]))
    me = bpy.data.meshes.new("Leaf"); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("Leaf", me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    bp.shade_smooth(ob)
    return ob


leaf = make_leaf(leaf_mat)
leaf.hide_render = False

# --- bush base (dark interior; mostly hidden by leaves) ------------------- #
base_parts = []
for x, y, z, r in [(0, 0, 0.30, 0.30), (-0.20, 0.04, 0.24, 0.22),
                   (0.19, -0.05, 0.25, 0.20), (0.02, 0.16, 0.22, 0.18),
                   (0.0, -0.14, 0.20, 0.17)]:
    base_parts.append(bp.ico("b", radius=r, subdiv=2, location=(x, y, z), mat=twig_mat))
base = bp.join(base_parts, name="BushBase")
bp.subsurf(base, levels=2, render=2)
bp.shade_smooth(base, auto_angle=bp.R(80))

# --- scatter leaves via particle hair ------------------------------------- #
base.modifiers.new("Leaves", 'PARTICLE_SYSTEM')
ps = base.particle_systems[-1]
s = ps.settings
s.type = 'HAIR'
s.count = 2600
s.hair_length = 0.18
s.use_advanced_hair = True
s.render_type = 'OBJECT'
s.instance_object = leaf
s.particle_size = 4.5          # object-instance scale (leaves were rendering ~6x small)
s.size_random = 0.5
s.use_rotations = True
s.rotation_mode = 'NOR'
s.rotation_factor_random = 0.8
s.phase_factor_random = 2.0
s.emit_from = 'FACE'
s.distribution = 'JIT'
s.use_modifier_stack = True
# NOTE: don't move/parent the source leaf — that would offset every instance.
# It renders once at the origin (tiny, hidden under the bush).

soft.studio_backdrop(light_strength=1.05, bg_top="#eaf2e7", bg_bottom="#cadcc4")
soft.soft_key(energy=360)
soft.soft_rim(energy=200)
bp.add_ground(color="#d2dfca")
bp.add_camera()
real.render_views([base], "bush_leafy", res=1000, samples=180, views=[("hero", 35, 18)], margin=1.5)
print("DONE bush_leafy")
