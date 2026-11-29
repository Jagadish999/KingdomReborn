"""Step 2c: proper animation pipeline.
 - remove the FBX clips that were imported straight onto SK_Mannequin (wrong units/axes)
 - import the Unreal-ready GLB of each Universal Animation Library with its own skeleton (Interchange)
 - build IK Rigs (auto retarget definition) for the UAL mesh and the UE5 Manny
 - build an IK Retargeter and batch-retarget every clip onto SKM_Manny_Simple
 - re-import the horse at a realistic scale
"""
import sys, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *

DL = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "ReferenceProjects/SourceDownloads/"
GLB = {
    "UAL1": DL + "Quaternius_UAL1/extracted/Universal Animation Library[Standard]/Unreal-Godot/UAL1_Standard.glb",
    "UAL2": DL + "Quaternius_UAL2/extracted/Universal Animation Library 2[Standard]/Unreal-Godot/UAL2_Standard.glb",
}
HORSE_FBX = DL + "Quaternius_FarmAnimals/extracted/FBX/Horse.fbx"
SRC = p("Animations/Quaternius/Source")
OUT = p("Animations/Quaternius")
RIGS = p("Animations/Retarget")
MANNY = "/Game/Characters/UE5_Mannequins/Meshes/SKM_Manny_Simple"

# 1) clean the bad clips
for a in eal.list_assets(OUT, recursive=False):
    eal.delete_asset(a.split(".")[0])
log("removed old FBX clips")
eal.make_directory(SRC)
eal.make_directory(RIGS)

# 2) import GLBs with Interchange (default pipeline -> skeletal mesh + skeleton + anim sequences)
def import_file(src, dest):
    t = unreal.AssetImportTask()
    t.set_editor_property("filename", src)
    t.set_editor_property("destination_path", dest)
    t.set_editor_property("automated", True)
    t.set_editor_property("replace_existing", True)
    t.set_editor_property("save", True)
    asset_tools.import_asset_tasks([t])
    return [str(x) for x in t.get_editor_property("imported_object_paths")]

src_meshes = {}
for key, path in GLB.items():
    dest = SRC + "/" + key
    res = import_file(path, dest)
    log("%s imported %d objects" % (key, len(res)))
    for a in eal.list_assets(dest, recursive=True):
        o = eal.load_asset(a)
        if isinstance(o, unreal.SkeletalMesh):
            src_meshes[key] = o
log("source meshes: %s" % {k: v.get_path_name() for k, v in src_meshes.items()})

# 3) IK rigs
def make_ik_rig(name, mesh):
    path = RIGS + "/" + name
    delete_if_exists(path)
    rig = asset_tools.create_asset(name, RIGS, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    ctrl = unreal.IKRigController.get_controller(rig)
    ctrl.set_skeletal_mesh(mesh)
    ok = ctrl.apply_auto_generated_retarget_definition()
    log("IK rig %s auto-definition=%s chains=%d" % (name, ok, len(ctrl.get_retarget_chains())))
    return rig

manny = unreal.load_asset(MANNY)
rig_manny = make_ik_rig("IK_FK_Manny", manny)

# 4) retargeter + batch retarget, per library
for key, mesh in src_meshes.items():
    rig_src = make_ik_rig("IK_FK_" + key, mesh)
    rtg_name = "RTG_FK_%s_to_Manny" % key
    delete_if_exists(RIGS + "/" + rtg_name)
    rtg = asset_tools.create_asset(rtg_name, RIGS, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(unreal.RetargetSourceOrTarget.SOURCE, rig_src)
    rc.set_ik_rig(unreal.RetargetSourceOrTarget.TARGET, rig_manny)
    try:
        rc.set_preview_mesh(unreal.RetargetSourceOrTarget.SOURCE, mesh)
        rc.set_preview_mesh(unreal.RetargetSourceOrTarget.TARGET, manny)
    except Exception as e:
        log("preview mesh: %s" % e)
    # UE 5.6+ retargeters run an op stack (pelvis motion, FK chains, IK, ...); without it the output is the ref pose
    rc.add_default_ops()
    rc.assign_ik_rig_to_all_ops(unreal.RetargetSourceOrTarget.SOURCE, rig_src)
    rc.assign_ik_rig_to_all_ops(unreal.RetargetSourceOrTarget.TARGET, rig_manny)
    for i in range(rc.get_num_retarget_ops()):
        rc.run_op_initial_setup(i)
    log("%s ops: %s" % (rtg_name, [str(rc.get_op_name(i)) for i in range(rc.get_num_retarget_ops())]))
    try:
        rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    except Exception as e:
        log("auto_map_chains: %s" % e)
    try:
        rc.auto_align_all_bones(unreal.RetargetSourceOrTarget.TARGET)
    except Exception as e:
        log("auto_align: %s" % e)
    anims = []
    for a in eal.list_assets(SRC + "/" + key, recursive=True):
        o = eal.load_asset(a)
        if isinstance(o, unreal.AnimSequence):
            anims.append(unreal.AssetData() if False else unreal.EditorAssetLibrary.find_asset_data(a))
    log("%s: %d clips to retarget" % (key, len(anims)))
    out = unreal.IKRetargetBatchOperation.duplicate_and_retarget(
        anims, mesh, manny, rtg, search="", replace="", prefix="", suffix="", target_path=OUT,
        use_source_path=False, include_referenced_assets=False, overwrite_existing_files=True)
    log("%s: retargeted %d assets" % (key, len(out)))

# give retargeted clips clean names
moved = 0
for a in eal.list_assets(OUT, recursive=False):
    o = eal.load_asset(a)
    if isinstance(o, unreal.AnimSequence) and o.get_editor_property("skeleton").get_name() == "SK_Mannequin":
        clean = o.get_name()
        for pre in ["UAL1_Standard_Anim_", "UAL2_Standard_Anim_", "UAL1_Standard", "UAL2_Standard", "Armature_", "Armature|"]:
            clean = clean.replace(pre, "")
        target = OUT + "/A_" + clean.lstrip("_")
        if eal.does_asset_exist(target):
            eal.delete_asset(a.split(".")[0])          # duplicate clip present in both libraries
        elif eal.rename_asset(a.split(".")[0], target):
            moved += 1
log("moved %d Manny clips to %s" % (moved, OUT))

# 5) horse at realistic scale (original is ~6 m tall)
for a in eal.list_assets(p("Horse"), recursive=False):
    name = a.rsplit("/", 1)[-1].split(".", 1)[0]
    if name in {"SK_Horse", "SK_Horse_Skeleton"} or name.startswith("A_Horse_"):
        eal.delete_asset(a.split(".")[0])
unreal.SystemLibrary.execute_console_command(None, "Interchange.FeatureFlags.Import.FBX false")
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
# scale (0.4) and facing (+X) are applied on the actor in the level instead
t = unreal.AssetImportTask()
t.set_editor_property("filename", HORSE_FBX)
t.set_editor_property("destination_path", p("Horse"))
t.set_editor_property("destination_name", "SK_Horse")
t.set_editor_property("automated", True)
t.set_editor_property("replace_existing", True)
t.set_editor_property("save", True)
t.set_editor_property("options", ui)
asset_tools.import_asset_tasks([t])
for a in eal.list_assets(p("Horse"), recursive=True):
    o = eal.load_asset(a)
    if isinstance(o, unreal.AnimSequence) and "Anim_Armature_" in o.get_name():
        eal.rename_asset(a.split(".")[0], p("Horse/A_Horse_" + o.get_name().split("Anim_Armature_")[1]))
horse = unreal.load_asset(p("Horse/SK_Horse"))
b = horse.get_bounds()
log("horse bounds origin=%s extent=%s" % (b.origin, b.box_extent))

# verification: pelvis height of a retargeted idle vs manny ref
al = unreal.AnimationLibrary
for n in ["A_Idle_Loop", "A_Sitting_Idle_Loop", "A_Death01", "A_Sword_Regular_C"]:
    a = load(OUT + "/" + n)
    if a:
        zs = [round(al.get_bone_pose_for_time(a, "pelvis", t * a.get_play_length() * 0.9, False).translation.z, 1) for t in (0, 0.5, 1)]
        log("check %s pelvis z over time=%s (ref 95.9)" % (n, zs))
log("final clip list: %s" % sorted(a.split("/")[-1].split(".")[0] for a in eal.list_assets(OUT, recursive=False)))
save_dir(ROOT)
log("step 2c done")
