import sys
import unreal

def log(m):
    unreal.log("FK> " + str(m))

log("python " + sys.version)
log("engine " + unreal.SystemLibrary.get_engine_version())
sk = unreal.load_asset("/Game/Characters/UE5_Mannequins/Meshes/SKM_Manny_Simple")
log("SKM_Manny_Simple: %s" % sk)
skel = unreal.load_asset("/Game/Characters/UE5_Mannequins/Meshes/SK_Mannequin")
log("SK_Mannequin: %s" % skel)
if sk:
    sockets = [s.socket_name for s in sk.get_editor_property("skeleton").get_editor_property("sockets")] if skel else []
    log("skeleton sockets: %s" % sockets)
for name in ["LevelSequence", "MovieSceneSkeletalAnimationTrack", "MaterialEditingLibrary", "AssetImportTask",
             "LevelEditorSubsystem", "EditorActorSubsystem", "FbxImportUI", "MovieSceneCameraCutTrack",
             "MovieSceneFadeTrack", "IKRetargetBatchOperation"]:
    log("%s: %s" % (name, hasattr(unreal, name)))
