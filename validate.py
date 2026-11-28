"""Re-import every exported GLB into a clean scene and report load status,
mesh/material/texture/tri counts. Run: Blender --background --python validate.py"""
import bpy, os, glob

GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "glb")


def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    for c in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for b in list(c):
            if b.users == 0:
                c.remove(b)


files = sorted(glob.glob(os.path.join(GLB, "*.glb")))
print(f"{'asset':28} {'meshes':>6} {'tris':>7} {'mats':>5} {'imgs':>5}  status")
print("-" * 70)
total = 0
for f in files:
    clear()
    try:
        bpy.ops.import_scene.gltf(filepath=f)
    except Exception as e:
        print(f"{os.path.basename(f):28} IMPORT FAILED: {e}")
        continue
    dg = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tris = 0
    for o in meshes:
        me = o.evaluated_get(dg).data
        tris += sum(max(0, len(p.vertices) - 2) for p in me.polygons)
    imgs = len([i for i in bpy.data.images if i.name not in ('Render Result', 'Viewer Node')])
    total += tris
    print(f"{os.path.basename(f):28} {len(meshes):>6} {tris:>7} "
          f"{len(bpy.data.materials):>5} {imgs:>5}  OK")
print("-" * 70)
print(f"{'TOTAL':28} {'':>6} {total:>7}")
