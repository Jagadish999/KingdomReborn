"""Step 2: import the Quaternius horse (own skeleton) and the Universal Animation Library
clips onto the UE5 Mannequin skeleton (bone names already match the UE mannequin)."""
import sys, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *

DL = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "ReferenceProjects/SourceDownloads/"
HORSE_FBX = DL + "Quaternius_FarmAnimals/extracted/FBX/Horse.fbx"
UAL = [
    DL + "Quaternius_UAL1/extracted/Universal Animation Library[Standard]/Unity/UAL1_Standard.fbx",
    DL + "Quaternius_UAL2/extracted/Universal Animation Library 2[Standard]/Unity/UAL2_Standard.fbx",
]
MANNY_SKEL = "/Game/Characters/UE5_Mannequins/Meshes/SK_Mannequin"

# use the classic FBX importer so FbxImportUI options (skeleton target etc.) are honoured
unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX false")


def run_task(src, dest, options, name=None):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", src)
    t.set_editor_property("destination_path", dest)
    if name:
        t.set_editor_property("destination_name", name)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    t.set_editor_property("options", options)
    asset_tools.import_asset_tasks([t])
    return list(t.get_editor_property("imported_object_paths"))


# ---------------------------------------------------------------- horse
ui = unreal.FbxImportUI()
ui.set_editor_property("import_mesh", True)
ui.set_editor_property("import_as_skeletal", True)
ui.set_editor_property("import_animations", True)
ui.set_editor_property("import_materials", False)
ui.set_editor_property("import_textures", False)
ui.set_editor_property("create_physics_asset", False)
ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_SKELETAL_MESH)
ui.skeletal_mesh_import_data.set_editor_property("import_morph_targets", False)
ui.anim_sequence_import_data.set_editor_property("import_bone_tracks", True)
ui.anim_sequence_import_data.set_editor_property("remove_redundant_keys", False)
paths = run_task(HORSE_FBX, p("Horse"), ui, "SK_Horse")
log("horse imported: %s" % paths)

# ---------------------------------------------------------------- mannequin animations
skel = unreal.load_asset(MANNY_SKEL)
for src in UAL:
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", False)
    ui.set_editor_property("import_as_skeletal", True)
    ui.set_editor_property("import_animations", True)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    ui.set_editor_property("skeleton", skel)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_ANIMATION)
    ui.anim_sequence_import_data.set_editor_property("import_bone_tracks", True)
    ui.anim_sequence_import_data.set_editor_property("remove_redundant_keys", False)
    ui.anim_sequence_import_data.set_editor_property("animation_length", unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    paths = run_task(src, p("Animations/Quaternius"), ui)
    log("UAL import %s -> %d assets" % (src.split("/")[-1], len(paths)))

# ---------------------------------------------------------------- report
reg = unreal.AssetRegistryHelpers.get_asset_registry()
for folder in [p("Horse"), p("Animations/Quaternius")]:
    for a in eal.list_assets(folder, recursive=True):
        obj = eal.load_asset(a)
        extra = ""
        if isinstance(obj, unreal.AnimSequence):
            extra = " len=%.2fs skel=%s" % (obj.get_play_length(), obj.get_editor_property("skeleton").get_name())
        log("  %s [%s]%s" % (a.split(".")[0], obj.get_class().get_name(), extra))

horse = load(p("Horse/SK_Horse"))
if horse:
    bones = horse.get_editor_property("skeleton")
    log("horse skeleton: %s" % bones.get_name())
save_dir(ROOT)
log("step 2 done")
