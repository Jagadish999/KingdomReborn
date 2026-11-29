import sys, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *
al = unreal.AnimationLibrary
src = [a for a in eal.list_assets(p("Animations/Quaternius/Source/UAL1"), recursive=True) if "Sitting_Idle" in a]
log("source sitting: %s" % src)
def probe(a, label):
    if not a:
        return
    try:
        n = al.get_num_frames(a)
    except Exception as e:
        n = "?%s" % e
    names = []
    try:
        names = [str(x) for x in al.get_animation_track_names(a)][:5]
    except Exception as e:
        names = ["err %s" % e]
    vals = []
    for t in [0.0, 0.5, 1.0]:
        try:
            vals.append(round(al.get_bone_pose_for_time(a, "pelvis", t, False).translation.z, 2))
        except Exception as e:
            vals.append("err")
    log("%s frames=%s tracks=%s pelvis_z=%s skel=%s" % (label, n, names, vals, a.get_editor_property("skeleton").get_name()))
for s in src:
    probe(eal.load_asset(s), "SRC " + s.split("/")[-1])
probe(load(p("Animations/Quaternius/A_Sitting_Idle_Loop")), "RTG Sitting")
probe(load(p("Animations/Quaternius/A_Sword_Regular_A")), "RTG Sword_A")
# what did the horse import create?
for a in eal.list_assets("/Game/FallenKing", recursive=True):
    if "orse" in a:
        log("horse-ish: " + a)
