"""
Headless Blender QA Validator for Hot Toys MMS510 Hulkbuster (Deluxe Version) v1.

Usage:
    blender --background model.blend --python qa_validate_mms510.py -- --gate 3 --render-dir ./qa_renders

Exit codes:
    0 -> All required checks for the requested gate passed.
    1 -> One or more gate checks failed (see stdout report).
"""

import argparse
import math
import os
import sys

try:
    import bpy
    from mathutils import Vector
except ImportError:
    print("ERROR: This script must be executed inside Blender (`blender --background ... --python qa_validate_mms510.py`).")
    sys.exit(1)


# --- Canonical MMS510 v1 Contract Constants ---
TARGET_HEIGHT_1_6 = 0.550          # 55.0 cm (1/6th scale in Blender meters)
TARGET_HEIGHT_1_1 = 3.300          # Optional 1:1 scale (6x)
HEIGHT_TOLERANCE_PCT = 0.04        # ±4% tolerance
FLOOR_Z_TOLERANCE = 0.008          # ±8 mm floor contact tolerance

MAX_TRIS_BASE = 120_000            # Base Hulkbuster + Mark 43 Bust
MAX_TRIS_TOTAL = 155_000           # Including Jackhammer + Locking Forearm + Damaged Chest

REQUIRED_SOCKETS = [
    "SOCKET_MK43_BUST",
    "SOCKET_CHEST_L",
    "SOCKET_ARM_L",
    "SOCKET_FOREARM_L",
    "SOCKET_FOREARM_R",
    "SOCKET_JH_FOREARM",
]

REQUIRED_CORE_BONES = [
    "ROOT",
    "PELVIS",
    "SPINE_LOWER",
    "CHEST_CORE",
    "LEG_UPPER_L",
    "LEG_UPPER_R",
    "LEG_LOWER_L",
    "LEG_LOWER_R",
    "FOOT_L",
    "FOOT_R",
    "CLAVICLE_PULL_L",
    "CLAVICLE_PULL_R",
    "PAULDRON_L",
    "PAULDRON_R",
    "ARM_UPPER_L",
    "ARM_UPPER_R",
    "ARM_LOWER_L",
    "ARM_LOWER_R",
    "HAND_L",
    "HAND_R",
    "HATCH_CHEST_MAIN_L",
    "HATCH_CHEST_MAIN_R",
    "HATCH_CHEST_UPPER_L",
    "HATCH_CHEST_UPPER_R",
    "HATCH_HELMET_ARM",
    "HATCH_HELMET_DOME",
    "MK43_BUST_ROOT",
    "MK43_HEAD",
]

REQUIRED_LED_MATERIALS = [
    "MAT_LED_HB_EYES",
    "MAT_LED_HB_REACTOR",
    "MAT_LED_HB_BACK",
    "MAT_LED_HB_PALMS",
    "MAT_LED_HB_LEGS",
    "MAT_LED_HB_FOREARMS",
    "MAT_LED_MK43_BUST",
    "MAT_LED_JACKHAMMER",
]


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="MMS510 Hulkbuster Blender QA Validator")
    parser.add_argument("--gate", type=int, default=3, choices=[1, 2, 3, 4, 5], help="Execution gate to validate (1-5)")
    parser.add_argument("--scale-mode", choices=["1_6", "1_1"], default="1_6", help="Expected world scale (0.55m or 3.30m)")
    parser.add_argument("--render-dir", type=str, default="", help="Optional directory to output 4-view QA renders")
    return parser.parse_args(argv)


def get_mesh_objects():
    return [obj for obj in bpy.data.objects if obj.type == "MESH" and not obj.hide_viewport]


def get_armatures():
    return [obj for obj in bpy.data.objects if obj.type == "ARMATURE"]


def compute_scene_bounds(meshes):
    min_v = Vector((float("inf"), float("inf"), float("inf")))
    max_v = Vector((float("-inf"), float("-inf"), float("-inf")))
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in meshes:
        eval_obj = obj.evaluated_get(depsgraph)
        for corner in eval_obj.bound_box:
            world_c = eval_obj.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, world_c.x)
            min_v.y = min(min_v.y, world_c.y)
            min_v.z = min(min_v.z, world_c.z)
            max_v.x = max(max_v.x, world_c.x)
            max_v.y = max(max_v.y, world_c.y)
            max_v.z = max(max_v.z, world_c.z)
    return min_v, max_v


def count_triangles(meshes):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    total_tris = 0
    for obj in meshes:
        eval_obj = obj.evaluated_get(depsgraph)
        mesh = eval_obj.to_mesh()
        mesh.calc_loop_triangles()
        total_tris += len(mesh.loop_triangles)
        eval_obj.to_mesh_clear()
    return total_tris


def check_unapplied_scales(objects):
    bad = []
    for obj in objects:
        sx, sy, sz = obj.scale
        if abs(sx - 1.0) > 1e-3 or abs(sy - 1.0) > 1e-3 or abs(sz - 1.0) > 1e-3:
            bad.append(f"{obj.name} ({sx:.3f}, {sy:.3f}, {sz:.3f})")
    return bad


def check_sockets():
    all_names = set(bpy.data.objects.keys())
    for arm in get_armatures():
        all_names.update(arm.data.bones.keys())
    return [s for s in REQUIRED_SOCKETS if s not in all_names]


def check_rigid_skinning(meshes):
    """Hard-surface armor rule: no vertex should be blended across > 1 bone."""
    offenders = []
    for obj in meshes:
        if not any(m.type == "ARMATURE" for m in obj.modifiers):
            continue
        blended_verts = 0
        for v in obj.data.vertices:
            active_groups = [g for g in v.groups if g.weight > 1e-4]
            if len(active_groups) > 1:
                blended_verts += 1
        if blended_verts > 0:
            offenders.append(f"{obj.name} ({blended_verts} multi-bone vertices)")
    return offenders


def check_leg_abduction_lock(armatures):
    """Verify MMS510 Manual P.20 rule: legs cannot spread apart (0 deg hip abduction) & pitch <= +-30 deg."""
    issues = []
    for arm in armatures:
        for bone_name in ("LEG_UPPER_L", "LEG_UPPER_R"):
            pbone = arm.pose.bones.get(bone_name)
            if not pbone:
                continue
            lim = next((c for c in pbone.constraints if c.type == "LIMIT_ROTATION"), None)
            if not lim:
                issues.append(f"{arm.name}:{bone_name} missing LIMIT_ROTATION constraint")
                continue
            if not lim.use_limit_x or math.degrees(abs(lim.min_x)) > 32.0 or math.degrees(abs(lim.max_x)) > 32.0:
                issues.append(
                    f"{arm.name}:{bone_name} pitch X limit [{math.degrees(lim.min_x):.1f}, {math.degrees(lim.max_x):.1f}] exceeds manual ±30°"
                )
            if not lim.use_limit_y or abs(lim.min_y) > 0.02 or abs(lim.max_y) > 0.02:
                issues.append(
                    f"{arm.name}:{bone_name} abduction/roll Y not locked near 0° (Manual P.20: Do not spread legs apart)"
                )
    return issues


def render_qa_views(render_dir, min_v, max_v):
    os.makedirs(render_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.image_settings.file_format = "PNG"

    center = (min_v + max_v) * 0.5
    height = max(max_v.z - min_v.z, 0.1)
    dist = height * 2.1

    cam_data = bpy.data.cameras.new("QA_Cam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = height * 1.25
    cam_obj = bpy.data.objects.new("QA_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    views = {
        "qa_01_front.png": Vector((center.x, center.y - dist, center.z)),
        "qa_02_back.png": Vector((center.x, center.y + dist, center.z)),
        "qa_03_left_side.png": Vector((center.x + dist, center.y, center.z)),
        "qa_04_hero_34.png": Vector((center.x - dist * 0.7, center.y - dist * 0.7, center.z + height * 0.15)),
    }

    for filename, loc in views.items():
        cam_obj.location = loc
        direction = center - loc
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(render_dir, filename)
        bpy.ops.render.render(write_still=True)

    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
    print(f"Rendered 4 QA views to: {os.path.abspath(render_dir)}")


def main():
    args = parse_args()
    failures = []
    warnings = []

    meshes = get_mesh_objects()
    armatures = get_armatures()
    target_h = TARGET_HEIGHT_1_6 if args.scale_mode == "1_6" else TARGET_HEIGHT_1_1

    print(f"=== MMS510 Hulkbuster QA Validator (Gate {args.gate}, Target Height {target_h:.3f}m) ===")
    print(f"Detected {len(meshes)} mesh objects, {len(armatures)} armatures.")

    # Gate 1+: Sockets
    missing_sockets = check_sockets()
    if missing_sockets:
        failures.append(f"Missing required modular sockets: {', '.join(missing_sockets)}")

    # Gate 2+: Bounds, height, floor grounding, unapplied scale
    if args.gate >= 2:
        if not meshes:
            failures.append("No visible mesh objects found in scene.")
        else:
            min_v, max_v = compute_scene_bounds(meshes)
            height = max_v.z - min_v.z
            print(f"Bounding Box: H={height:.4f}m, W={max_v.x - min_v.x:.4f}m, D={max_v.y - min_v.y:.4f}m, min_Z={min_v.z:.4f}m")
            if abs(height - target_h) / target_h > HEIGHT_TOLERANCE_PCT:
                failures.append(f"Height {height:.4f}m outside ±{int(HEIGHT_TOLERANCE_PCT*100)}% of {target_h:.3f}m")
            if abs(min_v.z) > FLOOR_Z_TOLERANCE:
                failures.append(f"Feet not grounded at Z=0 (min_z={min_v.z:.4f}m)")

            bad_scales = check_unapplied_scales(meshes + armatures)
            if bad_scales:
                failures.append(f"Unapplied object scales found: {', '.join(bad_scales[:8])}")

    # Gate 3+: Armature bones, rigid skinning, manual joint limits
    if args.gate >= 3:
        if not armatures:
            failures.append("No Armature found for Gate 3+.")
        else:
            all_bones = set()
            for arm in armatures:
                all_bones.update(arm.data.bones.keys())
            missing_bones = [b for b in REQUIRED_CORE_BONES if b not in all_bones]
            if missing_bones:
                failures.append(f"Missing required core bones: {', '.join(missing_bones)}")

            blended = check_rigid_skinning(meshes)
            if blended:
                failures.append(f"Non-rigid armor skinning detected (>1 bone/vertex): {', '.join(blended[:8])}")

            leg_issues = check_leg_abduction_lock(armatures)
            if leg_issues:
                failures.extend(leg_issues)

    # Gate 4+: Triangle budget & LED material channels
    if args.gate >= 4:
        tris = count_triangles(meshes)
        print(f"Total evaluated triangles: {tris:,}")
        if tris > MAX_TRIS_TOTAL:
            failures.append(f"Triangle count {tris:,} exceeds total Deluxe budget ({MAX_TRIS_TOTAL:,})")
        elif tris > MAX_TRIS_BASE:
            warnings.append(f"Triangle count {tris:,} exceeds base-only budget ({MAX_TRIS_BASE:,}); verify Deluxe arms are modular.")

        mat_names = set(bpy.data.materials.keys())
        missing_leds = [m for m in REQUIRED_LED_MATERIALS if m not in mat_names]
        if missing_leds:
            failures.append(f"Missing isolated LED emissive materials: {', '.join(missing_leds)}")

    # Optional 4-view QA renders
    if args.render_dir and meshes:
        min_v, max_v = compute_scene_bounds(meshes)
        render_qa_views(args.render_dir, min_v, max_v)

    print("\n--- QA SUMMARY ---")
    for w in warnings:
        print(f"[WARN] {w}")
    for f in failures:
        print(f"[FAIL] {f}")

    if failures:
        print(f"\nRESULT: FAILED ({len(failures)} error(s)). Fix issues before advancing past Gate {args.gate}.")
        sys.exit(1)
    else:
        print(f"\nRESULT: PASSED Gate {args.gate} cleanly.")
        sys.exit(0)


if __name__ == "__main__":
    main()
