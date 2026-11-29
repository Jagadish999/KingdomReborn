"""Probe hand_r frame in a sword pose so blades can be attached correctly."""
import sys, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *
anim = load(p("Animations/Quaternius/A_Sword_Idle"))
opts = unreal.AnimPoseEvaluationOptions()
pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(anim, 0.2, opts)
W = unreal.AnimPoseSpaces.WORLD
hand = unreal.AnimPoseExtensions.get_bone_pose(pose, "hand_r", W)
log("hand_r world loc=%s rot=%s" % (hand.translation, hand.rotation.rotator()))
for b in ["index_01_r", "middle_01_r", "pinky_01_r", "thumb_01_r", "lowerarm_r", "index_03_r", "middle_03_r"]:
    w = unreal.AnimPoseExtensions.get_bone_pose(pose, b, W)
    local = unreal.MathLibrary.inverse_transform_location(hand, w.translation)
    log("%s local-in-hand=%s" % (b, local))
