"""Check root drift in the horse clips and lock the root so the mesh stays on its actor (the sequence moves the actor)."""
import sys, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *
al = unreal.AnimationLibrary
for n in ["Idle", "Walk", "WalkSlow", "Run", "Jump", "Death"]:
    a = load(p("Horse/A_Horse_" + n))
    if not a:
        continue
    L = a.get_play_length()
    samples = []
    for b in ["root", "Body"]:
        try:
            samples.append((b, [tuple(round(c, 1) for c in (lambda v: (v.x, v.y, v.z))(al.get_bone_pose_for_time(a, b, t * L * 0.98, False).translation)) for t in (0, 0.5, 1)]))
        except Exception as e:
            samples.append((b, str(e)))
    a.set_editor_property("force_root_lock", True)
    try:
        a.set_editor_property("enable_root_motion", False)
    except Exception:
        pass
    eal.save_loaded_asset(a)
    log("A_Horse_%s len=%.2f %s -> root locked" % (n, L, samples))
