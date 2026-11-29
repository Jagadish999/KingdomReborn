"""Step 2d: clean clip names and verify the retargeted pose."""
import sys, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *

OUT = p("Animations/Quaternius")
for a in eal.list_assets(OUT, recursive=False):
    name = a.split("/")[-1].split(".")[0]
    for pre in ["A_UAL1_Standard", "A_UAL2_Standard"]:
        if name.startswith(pre):
            new = OUT + "/A_" + name[len(pre):].lstrip("_")
            if eal.does_asset_exist(new):
                eal.delete_asset(a.split(".")[0])      # duplicate (e.g. A_TPose in both libraries)
            else:
                eal.rename_asset(a.split(".")[0], new)
al = unreal.AnimationLibrary
for n in ["A_Idle_Loop", "A_Walk_Loop", "A_Sitting_Idle_Loop", "A_Sword_Regular_A"]:
    a = load(OUT + "/" + n)
    if a:
        log("%s len=%.2f pelvis=%s" % (n, a.get_play_length(), al.get_bone_pose_for_time(a, "pelvis", 0.0, False).translation))
for a in eal.list_assets(p("Horse"), recursive=True):
    o = eal.load_asset(a)
    log("horse asset %s [%s]" % (o.get_path_name(), o.get_class().get_name()))
save_dir(ROOT)
log("clips: %d" % len(eal.list_assets(OUT, recursive=False)))
