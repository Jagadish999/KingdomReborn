import sys, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *
al = unreal.AnimationLibrary
for n in ["Idle", "Walk", "Run"]:
    a = load(p("Horse/A_Horse_" + n))
    out = []
    for b in ["root", "Body", "Hips", "Torso"]:
        tr = al.get_bone_pose_for_time(a, b, 0.1, False)
        out.append("%s s=(%.2f,%.2f,%.2f) t=(%.0f,%.0f,%.0f)" % (b, tr.scale3d.x, tr.scale3d.y, tr.scale3d.z, tr.translation.x, tr.translation.y, tr.translation.z))
    log("%s frames=%d rate=%s | %s" % (n, al.get_num_frames(a), al.get_frame_rate(a) if hasattr(al, "get_frame_rate") else "?", " ; ".join(out)))
