"""Step 2b: sanity-check imported animations against the mannequin and inspect the horse rig."""
import sys, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *

Q = p("Animations/Quaternius/")
# the library's own preview meshes are not needed (characters use SKM_Manny_Simple)
for junk in ["UAL1_Standard", "UAL1_Standard_PhysicsAsset", "UAL2_Standard", "UAL2_Standard_PhysicsAsset"]:
    delete_if_exists(Q + junk)

al = unreal.AnimationLibrary
def bone(anim, b, t=0.0):
    tr = al.get_bone_pose_for_time(anim, b, t, False)
    return tr.translation

manny = unreal.load_asset("/Game/Characters/UE5_Mannequins/Meshes/SKM_Manny_Simple")
skm = unreal.SkeletalMeshEditorSubsystem if hasattr(unreal, "SkeletalMeshEditorSubsystem") else None
for name in ["UAL1_Standard_Anim_Armature_Idle_Loop", "UAL1_Standard_Anim_Armature_Walk_Loop",
             "UAL2_Standard_Anim_Armature_Sword_Regular_A", "UAL1_Standard_Anim_Armature_Sitting_Idle_Loop"]:
    a = unreal.load_asset(Q + name)
    log("%s: root=%s pelvis=%s hand_r=%s rate=%s" % (name.split("Armature_")[1], bone(a, "root"), bone(a, "pelvis"),
        bone(a, "hand_r"), 0))

# reference pose pelvis of the mannequin, via a ref-pose-like anim from the GASP-style skeleton is not available,
# so read the mesh's reference skeleton through the skeleton's ref pose helper
skel = unreal.load_asset("/Game/Characters/UE5_Mannequins/Meshes/SK_Mannequin")
try:
    ref = skel.get_reference_pose()
    log("manny ref pose pelvis=%s" % ref.get_ref_bone_pose("pelvis", unreal.AnimPoseSpaces.LOCAL).translation)
except Exception as e:
    log("ref pose read failed: %s" % e)

horse = unreal.load_asset(p("Horse/SK_Horse"))
hs = horse.get_editor_property("skeleton")
try:
    ref = hs.get_reference_pose()
    names = ref.get_bone_names()
    log("horse bones (%d): %s" % (len(names), [str(n) for n in names]))
    for n in names:
        t = ref.get_bone_pose(n, unreal.AnimPoseSpaces.WORLD).translation
        log("  horse %s world=%s" % (n, t))
except Exception as e:
    log("horse bone read failed: %s" % e)
b = horse.get_bounds()
log("horse bounds origin=%s extent=%s" % (b.origin, b.box_extent))
mb = manny.get_bounds()
log("manny bounds origin=%s extent=%s" % (mb.origin, mb.box_extent))
mats = horse.get_editor_property("materials")
log("horse material slots: %d ; manny slots: %d" % (len(mats), len(manny.get_editor_property("materials"))))
save_dir(ROOT)
