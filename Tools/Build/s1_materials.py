"""Step 1: folder structure, master material, one material instance per group, greybox and FX materials."""
import sys, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *

ensure_folders()
MAT = p("Materials")

# ---------------------------------------------------------------- master material
def build_master():
    path = MAT + "/M_FK_Master"
    delete_if_exists(path)
    m = asset_tools.create_asset("M_FK_Master", MAT, unreal.Material, unreal.MaterialFactoryNew())
    bc = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, -200)
    bc.set_editor_property("parameter_name", "BaseColor")
    bc.set_editor_property("default_value", unreal.LinearColor(0.5, 0.5, 0.5, 1))
    met = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 0)
    met.set_editor_property("parameter_name", "Metallic")
    met.set_editor_property("default_value", 0.0)
    rou = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 100)
    rou.set_editor_property("parameter_name", "Roughness")
    rou.set_editor_property("default_value", 0.6)
    em = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -800, 250)
    em.set_editor_property("parameter_name", "EmissiveColor")
    em.set_editor_property("default_value", unreal.LinearColor(0, 0, 0, 1))
    ems = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -800, 450)
    ems.set_editor_property("parameter_name", "EmissiveStrength")
    ems.set_editor_property("default_value", 0.0)
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -400, 300)
    mel.connect_material_expressions(em, "", mul, "A")
    mel.connect_material_expressions(ems, "", mul, "B")
    mel.connect_material_property(bc, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(met, "", unreal.MaterialProperty.MP_METALLIC)
    mel.connect_material_property(rou, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    m.set_editor_property("used_with_skeletal_mesh", True)
    mel.recompile_material(m)
    return m


def build_smoke():
    path = MAT + "/M_FK_Smoke"
    delete_if_exists(path)
    m = asset_tools.create_asset("M_FK_Smoke", MAT, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    col = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -600, -100)
    col.set_editor_property("parameter_name", "Color")
    col.set_editor_property("default_value", unreal.LinearColor(0.05, 0.05, 0.05, 1))
    op = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -600, 150)
    op.set_editor_property("parameter_name", "Opacity")
    op.set_editor_property("default_value", 0.35)
    # soft edges: fresnel-based fade so spheres read as puffs
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -600, 300)
    one_minus = mel.create_material_expression(m, unreal.MaterialExpressionOneMinus, -400, 300)
    mel.connect_material_expressions(fr, "", one_minus, "")
    mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
    mel.connect_material_expressions(op, "", mul, "A")
    mel.connect_material_expressions(one_minus, "", mul, "B")
    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(m)
    return m


master = build_master()
smoke = build_smoke()


def mi(name, parent, color=None, metallic=None, rough=None, emissive=None, strength=None, opacity=None):
    path = MAT + "/" + name
    delete_if_exists(path)
    inst = asset_tools.create_asset(name, MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(inst, parent)
    if color is not None:
        key = "BaseColor" if parent == master else "Color"
        mel.set_material_instance_vector_parameter_value(inst, key, unreal.LinearColor(*color, 1))
    if metallic is not None:
        mel.set_material_instance_scalar_parameter_value(inst, "Metallic", metallic)
    if rough is not None:
        mel.set_material_instance_scalar_parameter_value(inst, "Roughness", rough)
    if emissive is not None:
        mel.set_material_instance_vector_parameter_value(inst, "EmissiveColor", unreal.LinearColor(*emissive, 1))
    if strength is not None:
        mel.set_material_instance_scalar_parameter_value(inst, "EmissiveStrength", strength)
    if opacity is not None:
        mel.set_material_instance_scalar_parameter_value(inst, "Opacity", opacity)
    mel.update_material_instance(inst)
    log("material instance " + name)
    return inst


# Characters (GDD: groups told apart only by material)
mi("MI_King_Gold",         master, (1.0, 0.70, 0.25), 1.0, 0.18)
mi("MI_EnemyKing_DarkRed", master, (0.12, 0.005, 0.005), 0.9, 0.35)
mi("MI_Loyal_Blue",        master, (0.04, 0.12, 0.55), 0.5, 0.45)
mi("MI_Traitor_Blue",      master, (0.04, 0.12, 0.55), 0.5, 0.45)   # identical to loyal before the betrayal
mi("MI_Traitor_Revealed",  master, (0.10, 0.10, 0.12), 0.6, 0.5)    # ash grey after they turn
mi("MI_General_DarkBlue",  master, (0.015, 0.045, 0.20), 0.6, 0.4)  # subtle hint
mi("MI_Enemy_Red",         master, (0.55, 0.03, 0.02), 0.5, 0.45)
mi("MI_Servant_Grey",      master, (0.30, 0.30, 0.30), 0.0, 0.8)
mi("MI_Civilian_Brown",    master, (0.25, 0.14, 0.07), 0.0, 0.85)
# Horses
mi("MI_Horse_White",       master, (0.85, 0.82, 0.78), 0.0, 0.7)
mi("MI_Horse_Brown",       master, (0.22, 0.11, 0.05), 0.0, 0.7)
mi("MI_Horse_Black",       master, (0.02, 0.02, 0.02), 0.2, 0.5)
# Weapons and props
mi("MI_Steel",             master, (0.75, 0.75, 0.78), 1.0, 0.25)
mi("MI_Wood",              master, (0.20, 0.11, 0.05), 0.0, 0.8)
mi("MI_Banner_Blue",       master, (0.03, 0.10, 0.60), 0.0, 0.7, (0.03, 0.10, 0.6), 0.3)
mi("MI_Banner_Red",        master, (0.60, 0.03, 0.02), 0.0, 0.7, (0.6, 0.03, 0.02), 0.3)
mi("MI_Gold_Trim",         master, (1.0, 0.70, 0.25), 1.0, 0.2)
# Greybox
mi("MI_GB_Stone",          master, (0.40, 0.40, 0.40), 0.0, 0.9)
mi("MI_GB_StoneDark",      master, (0.22, 0.22, 0.23), 0.0, 0.9)
mi("MI_GB_Ground",         master, (0.20, 0.14, 0.08), 0.0, 0.95)
mi("MI_GB_Grass",          master, (0.10, 0.16, 0.05), 0.0, 0.95)
mi("MI_GB_House",          master, (0.18, 0.18, 0.18), 0.0, 0.9)
mi("MI_GB_Roof",           master, (0.28, 0.09, 0.05), 0.0, 0.85)
mi("MI_GB_Carpet",         master, (0.35, 0.02, 0.02), 0.0, 0.9)
mi("MI_GB_Rock",           master, (0.30, 0.28, 0.26), 0.0, 0.95)
mi("MI_GB_Charred",        master, (0.03, 0.03, 0.03), 0.0, 1.0)
# Fire and smoke (greybox VFX)
mi("MI_Fire",              master, (1.0, 0.35, 0.05), 0.0, 1.0, (1.0, 0.30, 0.03), 40.0)
mi("MI_Ember",             master, (1.0, 0.6, 0.1), 0.0, 1.0, (1.0, 0.5, 0.05), 80.0)
mi("MI_Smoke_Dark",        smoke, (0.03, 0.03, 0.03), opacity=0.45)
mi("MI_Smoke_Grey",        smoke, (0.12, 0.11, 0.10), opacity=0.30)
mi("MI_Dust",              smoke, (0.35, 0.28, 0.20), opacity=0.25)

save_dir(ROOT)
log("step 1 done")
