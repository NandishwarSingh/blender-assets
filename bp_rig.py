"""
bp_rig.py — reusable rigging layer for the pipeline.

Build an armature from a bone list, bind meshes with automatic weights, pose it,
and export a skinned (animation-ready) GLB. Works for any skeleton (humanoids,
creatures) since bones are given as explicit coordinates.

    import bp_common as bp
    import bp_rig as rig
"""
import os
import math
import bpy
import bp_common as bp


def build_armature(name, bones):
    """bones: list of (bone_name, head_xyz, tail_xyz, parent_name_or_None)."""
    arm = bpy.data.armatures.new(name)
    rigobj = bpy.data.objects.new(name, arm)
    bpy.context.collection.objects.link(rigobj)
    bpy.context.view_layer.objects.active = rigobj
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    for bn, head, tail, parent in bones:
        b = eb.new(bn)
        b.head = head
        b.tail = tail
        if parent and parent in eb:
            b.parent = eb[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    return rigobj


def bind_auto(rigobj, meshes):
    """Parent meshes to the armature with automatic (bone-heat) weights."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes:
        o.select_set(True)
    rigobj.select_set(True)
    bpy.context.view_layer.objects.active = rigobj
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')


def apply_pose(rigobj, pose):
    """pose: dict bone_name -> (rx, ry, rz) in DEGREES."""
    bpy.context.view_layer.objects.active = rigobj
    bpy.ops.object.mode_set(mode='POSE')
    for name, (rx, ry, rz) in pose.items():
        b = rigobj.pose.bones.get(name)
        if b:
            b.rotation_mode = 'XYZ'
            b.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
    bpy.ops.object.mode_set(mode='OBJECT')


def pose_rotate(rigobj, moves):
    """Deterministic posing: rotate each bone about a GLOBAL axis (roll-independent)
    by converting that axis into the bone's rest-local frame and applying a
    quaternion. moves: list of (bone_name, angle_deg, axis 'X'|'Y'|'Z')."""
    from mathutils import Vector, Quaternion
    G = {'X': Vector((1, 0, 0)), 'Y': Vector((0, 1, 0)), 'Z': Vector((0, 0, 1))}
    bpy.context.view_layer.objects.active = rigobj
    bpy.ops.object.mode_set(mode='POSE')
    for name, ang, axis in moves:
        pb = rigobj.pose.bones.get(name)
        if not pb:
            continue
        local_axis = pb.bone.matrix_local.to_3x3().inverted() @ G[axis]
        q = Quaternion(local_axis.normalized(), math.radians(ang))
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = pb.rotation_quaternion @ q
    bpy.ops.object.mode_set(mode='OBJECT')


def export_rigged_glb(rigobj, meshes, name):
    """Skinned GLB (armature + meshes) — glTF skeletal-animation ready."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in list(meshes) + [rigobj]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = rigobj
    path = os.path.join(bp.OUT_GLB, f"{name}.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_skins=True, export_yup=True, export_materials='EXPORT',
                              export_cameras=False, export_lights=False)
    return path


def humanoid_bones(J):
    """Standard biped bone list from a joints dict with CENTRE + LEFT keys:
    pelvis,spine,chest,neck,head, shl,elb,wri,hnd, hip,knee,ank,foot.
    Right side is auto-mirrored on X."""
    def mx(c):
        return (-c[0], c[1], c[2])
    B = [("spine", J["pelvis"], J["spine"], None),
         ("spine.001", J["spine"], J["chest"], "spine"),
         ("neck", J["chest"], J["neck"], "spine.001"),
         ("head", J["neck"], J["head"], "neck")]
    for s, t in (("L", lambda c: c), ("R", mx)):
        B += [(f"upperarm.{s}", t(J["shl"]), t(J["elb"]), "spine.001"),
              (f"forearm.{s}", t(J["elb"]), t(J["wri"]), f"upperarm.{s}"),
              (f"hand.{s}", t(J["wri"]), t(J["hnd"]), f"forearm.{s}"),
              (f"thigh.{s}", t(J["hip"]), t(J["knee"]), "spine"),
              (f"shin.{s}", t(J["knee"]), t(J["ank"]), f"thigh.{s}"),
              (f"foot.{s}", t(J["ank"]), t(J["foot"]), f"shin.{s}")]
    return B
