"""Step 3: The Fallen King demo map + master cinematic.

Builds /Game/FallenKing/Maps/L_FallenKing_Demo with five greybox locations
(palace interior, courtyard, gate, battlefield, burning kingdom), the whole cast on
UE5 Mannequins (told apart by material instance only), and the master Level Sequence
/Game/FallenKing/Cinematics/LS_FallenKing_Demo that plays the GDD scene flow:

  0-34s   Opening cinematic: armour fitting, walk to courtyard, mount, ride out of the gate
  34-52s  Beat 1  The betrayal: march, half the army breaks away
  52-80s  Beat 2  Charge, battle, duel with the enemy king
  80-96s  Beat 3  The backstab: the general kills the king, loyal soldiers fall
  96-118s Beat 4  The kingdom falls: burning streets, smoke, fleeing people
"""
import sys, math, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *

V = unreal.Vector
def R(pitch=0.0, yaw=0.0, roll=0.0):
    # unreal.Rotator's positional order is (roll, pitch, yaw) - always use keywords
    return unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw)
FPS = 30
MAP = p("Maps/L_FallenKing_Demo")
SEQ_NAME = "LS_FallenKing_Demo"

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

# ------------------------------------------------------------------ assets
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube")
CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder")
SPHERE = unreal.load_asset("/Engine/BasicShapes/Sphere")
CONE = unreal.load_asset("/Engine/BasicShapes/Cone")
PLANE = unreal.load_asset("/Engine/BasicShapes/Plane")
MANNY = unreal.load_asset("/Game/Characters/UE5_Mannequins/Meshes/SKM_Manny_Simple")
HORSE = unreal.load_asset(p("Horse/SK_Horse"))
M = {n: unreal.load_asset(p("Materials/" + n)) for n in [
    "MI_King_Gold", "MI_EnemyKing_DarkRed", "MI_Loyal_Blue", "MI_Traitor_Blue", "MI_General_DarkBlue",
    "MI_Enemy_Red", "MI_Servant_Grey", "MI_Civilian_Brown", "MI_Horse_White", "MI_Horse_Black", "MI_Steel",
    "MI_Wood", "MI_Banner_Blue", "MI_Banner_Red", "MI_Gold_Trim", "MI_GB_Stone", "MI_GB_StoneDark",
    "MI_GB_Ground", "MI_GB_Grass", "MI_GB_House", "MI_GB_Roof", "MI_GB_Carpet", "MI_GB_Rock", "MI_GB_Charred",
    "MI_Fire", "MI_Ember", "MI_Smoke_Dark", "MI_Smoke_Grey", "MI_Dust"]}
ANIM_DIR = p("Animations/Quaternius/")
_anim_cache = {}
def A(name):
    if name not in _anim_cache:
        _anim_cache[name] = unreal.load_asset(ANIM_DIR + "A_" + name) if not name.startswith("Horse_") \
            else unreal.load_asset(p("Horse/A_" + name))
        if not _anim_cache[name]:
            log("MISSING ANIM " + name)
    return _anim_cache[name]

# ------------------------------------------------------------------ level

def spawn_mesh(mesh, loc, rot=None):
    rot = rot or R(0, 0, 0)
    if isinstance(mesh, unreal.SkeletalMesh):
        a = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, loc, rot)
        smc = a.skeletal_mesh_component
        try:
            smc.set_skeletal_mesh_asset(mesh)
        except Exception:
            smc.set_skeletal_mesh(mesh)
    else:
        a = eas.spawn_actor_from_class(unreal.StaticMeshActor, loc, rot)
        a.static_mesh_component.set_static_mesh(mesh)
    return a
WORLD = unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
log("new level " + MAP)

def label(actor, name, folder):
    actor.set_actor_label(name)
    actor.set_folder_path(folder)
    return actor

def box(name, folder, center, size, mat, rot=(0, 0, 0), mesh=None):
    """Greybox block: center in cm, size in cm (basic shapes are 100 cm)."""
    mesh = mesh or CUBE
    a = spawn_mesh(mesh, V(*center), R(rot[1], rot[2], rot[0]))  # rot given as (roll, pitch, yaw)
    a.set_actor_scale3d(V(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    smc = a.static_mesh_component
    smc.set_material(0, M[mat])
    smc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    return label(a, name, folder)

def light(cls, name, folder, loc, rot=(0, 0, 0), **props):
    a = eas.spawn_actor_from_class(cls, V(*loc), R(rot[1], rot[2], rot[0]))
    comp = a.get_component_by_class(unreal.LightComponent) if cls != unreal.SkyLight else a.get_component_by_class(unreal.SkyLightComponent)
    for k, v in props.items():
        try:
            comp.set_editor_property(k, v)
        except Exception as e:
            log("light prop %s: %s" % (k, e))
    return label(a, name, folder)

# ---------------- sky and global lighting
sun = light(unreal.DirectionalLight, "Sun", "Lighting", (0, 0, 2000), (0, -38, 35), intensity=6.0,
            light_color=unreal.Color(r=255, g=240, b=220, a=255))
try:
    sun.get_component_by_class(unreal.DirectionalLightComponent).set_editor_property("atmosphere_sun_light", True)
    sun.get_component_by_class(unreal.LightComponent).set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
except Exception as e:
    log("sun: %s" % e)
label(eas.spawn_actor_from_class(unreal.SkyAtmosphere, V(0, 0, 0)), "SkyAtmosphere", "Lighting")
sky = light(unreal.SkyLight, "SkyLight", "Lighting", (0, 0, 1500))
try:
    sc = sky.get_component_by_class(unreal.SkyLightComponent)
    sc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    sc.set_editor_property("real_time_capture", True)
except Exception as e:
    log("skylight: %s" % e)
fog = label(eas.spawn_actor_from_class(unreal.ExponentialHeightFog, V(0, 0, -200)), "HeightFog", "Lighting")
try:
    fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    fc.set_editor_property("fog_density", 0.0025)
    fc.set_editor_property("fog_height_falloff", 0.35)
    fc.set_fog_inscattering_color(unreal.LinearColor(0.11, 0.095, 0.085, 1.0))   # neutral warm haze, not sky-blue
    fc.set_editor_property("sky_light_capture_affects_height_fog_strength", 0.0) if hasattr(fc, "sky_light_capture_affects_height_fog_strength") else None
except Exception as e:
    log("fog: %s" % e)
try:
    label(eas.spawn_actor_from_class(unreal.VolumetricCloud, V(0, 0, 0)), "Clouds", "Lighting")
except Exception as e:
    log("clouds: %s" % e)
ppv = label(eas.spawn_actor_from_class(unreal.PostProcessVolume, V(0, 0, 0)), "PostProcess", "Lighting")
ppv.set_editor_property("unbound", True)
try:
    s = ppv.get_editor_property("settings")
    s.set_editor_property("override_auto_exposure_min_brightness", True)
    s.set_editor_property("auto_exposure_min_brightness", 0.6)
    s.set_editor_property("override_auto_exposure_max_brightness", True)
    s.set_editor_property("auto_exposure_max_brightness", 2.0)
    s.set_editor_property("override_vignette_intensity", True)
    s.set_editor_property("vignette_intensity", 0.55)
    s.set_editor_property("override_film_grain_intensity", True)
    s.set_editor_property("film_grain_intensity", 0.15)
    ppv.set_editor_property("settings", s)
except Exception as e:
    log("ppv: %s" % e)
# the player pawn spawns far away under the map; the cinematic owns the camera
label(eas.spawn_actor_from_class(unreal.PlayerStart, V(-30000, -30000, -5000)), "PlayerStart_OutOfView", "Gameplay")

# ---------------- PALACE INTERIOR  (x -1500..1500, y -1000..1000, h 900)
F = "Environment/Palace"
box("Palace_Floor", F, (0, 0, -10), (3000, 2000, 20), "MI_GB_StoneDark")
box("Palace_Ceiling", F, (0, 0, 910), (3000, 2000, 20), "MI_GB_Stone")
box("Palace_Wall_N", F, (0, 1025, 450), (3000, 50, 900), "MI_GB_Stone")
box("Palace_Wall_S", F, (0, -1025, 450), (3000, 50, 900), "MI_GB_Stone")
box("Palace_Wall_W", F, (-1525, 0, 450), (50, 2100, 900), "MI_GB_Stone")
# east wall with a 500x550 doorway to the courtyard
box("Palace_Wall_E_L", F, (1525, -625, 450), (50, 850, 900), "MI_GB_Stone")
box("Palace_Wall_E_R", F, (1525, 625, 450), (50, 850, 900), "MI_GB_Stone")
box("Palace_Wall_E_Top", F, (1525, 0, 725), (50, 400, 350), "MI_GB_Stone")
for i, x in enumerate([-900, -300, 300, 900]):
    for side in (-1, 1):
        box("Palace_Pillar_%d_%s" % (i, "N" if side > 0 else "S"), F, (x, side * 620, 450), (90, 90, 900), "MI_GB_Stone", mesh=CYL)
box("Palace_ThronePlatform", F, (-1200, 0, 20), (500, 900, 40), "MI_GB_Carpet")
box("Palace_Throne_Seat", F, (-1300, 0, 90), (120, 140, 100), "MI_Gold_Trim")
box("Palace_Throne_Back", F, (-1370, 0, 220), (30, 140, 260), "MI_Gold_Trim")
box("Palace_Carpet", F, (150, 0, 1), (2600, 320, 2), "MI_GB_Carpet")
for i, x in enumerate([-1000, 0, 1000]):
    box("Palace_Banner_N_%d" % i, F, (x, 995, 520), (220, 6, 420), "MI_Banner_Blue")
    box("Palace_Banner_S_%d" % i, F, (x, -995, 520), (220, 6, 420), "MI_Banner_Blue")
for i, (x, y) in enumerate([(-900, 0), (0, 400), (0, -400), (900, 0), (-1200, 0)]):
    light(unreal.PointLight, "Palace_Torch_%d" % i, "Lighting/Palace", (x, y, 650), intensity=450.0,
          light_color=unreal.Color(r=255, g=180, b=110, a=255), attenuation_radius=2400.0)

# ---------------- COURTYARD  (x 1550..5500, y -2000..2000) + GATE at x=5500
F = "Environment/Courtyard"
box("Court_Floor", F, (3525, 0, -10), (3950, 4000, 20), "MI_GB_Stone")
box("Court_Wall_N", F, (3525, 2025, 600), (3950, 50, 1200), "MI_GB_StoneDark")
box("Court_Wall_S", F, (3525, -2025, 600), (3950, 50, 1200), "MI_GB_StoneDark")
box("Court_PalaceFacade", F, (1575, 1300, 750), (50, 1400, 1500), "MI_GB_Stone")
box("Court_PalaceFacade2", F, (1575, -1300, 750), (50, 1400, 1500), "MI_GB_Stone")
box("Court_PalaceFacadeTop", F, (1575, 0, 1200), (50, 1200, 600), "MI_GB_Stone")
F = "Environment/Gate"
box("Gate_Wall_L", F, (5525, -1225, 600), (50, 1550, 1200), "MI_GB_StoneDark")
box("Gate_Wall_R", F, (5525, 1225, 600), (50, 1550, 1200), "MI_GB_StoneDark")
box("Gate_Tower_L", F, (5525, -575, 800), (600, 300, 1600), "MI_GB_Stone")
box("Gate_Tower_R", F, (5525, 575, 800), (600, 300, 1600), "MI_GB_Stone")
box("Gate_Arch", F, (5525, 0, 1150), (600, 850, 300), "MI_GB_Stone")
box("Gate_Door_Raised", F, (5525, 0, 900), (40, 820, 200), "MI_Wood")
for i, y in enumerate([-575, 575]):
    box("Gate_Banner_%d" % i, F, (5840, y, 1050), (6, 220, 600), "MI_Banner_Blue")
for i, (x, y) in enumerate([(2400, 1990), (3600, 1990), (4800, 1990), (2400, -1990), (3600, -1990), (4800, -1990)]):
    box("Court_Banner_%d" % i, "Environment/Courtyard", (x, y - math.copysign(30, y), 800), (240, 6, 480), "MI_Banner_Blue")

# ---------------- BATTLEFIELD (x 5500..45000)
F = "Environment/Battlefield"
box("Field_Ground", F, (25000, 0, -12), (42000, 30000, 20), "MI_GB_Grass")
box("Field_Road", F, (14000, 0, -1), (17000, 900, 2), "MI_GB_Ground")
import random
random.seed(7)
for i in range(70):
    x = random.uniform(7000, 42000)
    y = random.choice([-1, 1]) * random.uniform(2500, 13000)
    s = random.uniform(120, 700)
    mesh = random.choice([CUBE, SPHERE, SPHERE])
    box("Rock_%02d" % i, F + "/Rocks", (x, y, s * 0.25), (s, s * random.uniform(0.7, 1.3), s * random.uniform(0.4, 0.8)),
        "MI_GB_Rock", rot=(0, random.uniform(-10, 10), random.uniform(0, 360)), mesh=mesh)
for i in range(6):   # gentle hills
    box("Hill_%d" % i, F, (12000 + i * 6000, (-1) ** i * 9000, -800), (6000, 5000, 1500), "MI_GB_Grass", mesh=SPHERE)
# enemy camp banners
for i, y in enumerate([-1500, -500, 500, 1500]):
    box("Enemy_Pole_%d" % i, F + "/EnemyCamp", (27200, y, 300), (12, 12, 600), "MI_Wood", mesh=CYL)
    box("Enemy_Flag_%d" % i, F + "/EnemyCamp", (27200, y + 70, 480), (4, 140, 200), "MI_Banner_Red")

# ---------------- BURNING KINGDOM (street along X at y = 30000)
CY = 30000
F = "Environment/City"
box("City_Ground", F, (0, CY, -12), (10000, 5000, 20), "MI_GB_Ground")
box("City_Street", F, (0, CY, -1), (9000, 700, 2), "MI_GB_StoneDark")
burning = []
for side in (-1, 1):
    for i in range(12):
        x = -3850 + i * 700
        y = CY + side * 850
        h = 380 + (i * 37 % 120)
        mat = "MI_GB_Charred" if (i + side) % 3 == 0 else "MI_GB_House"
        box("House_%s_%02d" % ("N" if side > 0 else "S", i), F + "/Houses", (x, y, h / 2), (520, 520, h), mat)
        box("Roof_%s_%02d" % ("N" if side > 0 else "S", i), F + "/Houses", (x, y, h + 90), (520, 380, 380), "MI_GB_Roof",
            rot=(45, 0, 0))
        if (i + (1 if side > 0 else 0)) % 2 == 0:
            burning.append((x, y, h + 150))
for j, (x, y, z) in enumerate(burning):
    for k in range(3):
        box("Fire_%02d_%d" % (j, k), "VFX/Fire", (x - 120 + k * 120, y + (k - 1) * 60, z + (k % 2) * 60),
            (110 + 40 * (k % 2), 110, 260 + 80 * k), "MI_Fire", mesh=CONE)
    box("Ember_%02d" % j, "VFX/Fire", (x, y, z + 260), (60, 60, 60), "MI_Ember", mesh=SPHERE)
    light(unreal.PointLight, "FireLight_%02d" % j, "VFX/Fire", (x, y + (-250 if y > CY else 250), z + 100),
          intensity=1500.0, light_color=unreal.Color(r=255, g=100, b=25, a=255), attenuation_radius=2200.0)
for i in range(8):   # rubble
    box("Rubble_%d" % i, F, (-3000 + i * 850, CY + (-1) ** i * 280, 30), (160, 120, 60), "MI_GB_Charred",
        rot=(0, 0, i * 40))
log("greybox built")

# ------------------------------------------------------------------ characters
CAST = "Characters"

def character(name, folder, loc, yaw_deg, mat):
    """UE5 Manny facing yaw_deg (0 = +X). Manny's mesh faces +Y so the actor yaw is yaw-90."""
    a = spawn_mesh(MANNY, V(*loc), R(0, yaw_deg - 90, 0))
    smc = a.skeletal_mesh_component
    for i in range(2):
        smc.set_material(i, M[mat])
    smc.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    return label(a, name, CAST + "/" + folder)

HORSE_SCALE = 0.4
def horse(name, loc, yaw_deg, mat):
    a = spawn_mesh(HORSE, V(*loc), R(0, yaw_deg - 90, 0))
    a.set_actor_scale3d(V(HORSE_SCALE, HORSE_SCALE, HORSE_SCALE))
    smc = a.skeletal_mesh_component
    for i in range(2):
        smc.set_material(i, M[mat])
    smc.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    return label(a, name, CAST + "/Horses")

# sword built in the hand_r frame: grip axis = +Z, fist centre ~(-2.5,-5.5,0)
GRIP = V(-2.5, -5.5, 0.0)
BLADE_ROT = unreal.MathLibrary.make_rot_from_zx(V(0, -0.15, 1), V(-1, 0, 0))
def attach_part(owner, mesh, mat, rel_loc, size, socket="hand_r", rot=None):
    part = spawn_mesh(mesh, owner.get_actor_location())
    part.set_actor_scale3d(V(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    part.static_mesh_component.set_material(0, M[mat])
    part.static_mesh_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    part.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    part.attach_to_actor(owner, socket, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET,
                         unreal.AttachmentRule.KEEP_WORLD, False)
    rc = part.root_component
    rc.set_editor_property("relative_location", rel_loc)
    rc.set_editor_property("relative_rotation", rot if rot is not None else BLADE_ROT)
    part.set_folder_path(owner.get_folder_path())
    part.set_actor_label(owner.get_actor_label() + "_" + mesh.get_name())
    return part

def axis(t):   # point along the grip axis, t cm from the fist centre
    d = unreal.MathLibrary.get_up_vector(BLADE_ROT)
    return V(GRIP.x + d.x * t, GRIP.y + d.y * t, GRIP.z + d.z * t)

def give_sword(owner, gold=False):
    attach_part(owner, CYL, "MI_Wood", axis(0), (4, 4, 18))                       # grip
    attach_part(owner, CUBE, "MI_Gold_Trim" if gold else "MI_Steel", axis(11), (5, 26, 4))   # guard
    attach_part(owner, CUBE, "MI_Gold_Trim" if gold else "MI_Steel", axis(64), (2, 7, 100))  # blade

def give_back_banner(owner, mat):
    attach_part(owner, CYL, "MI_Wood", V(0, -18, 150), (5, 5, 260), socket="", rot=R(0, 0, 0))
    attach_part(owner, CUBE, mat, V(0, -22, 230), (3, 70, 90), socket="", rot=R(0, 0, 0))

def give_crown(owner):
    attach_part(owner, CYL, "MI_Gold_Trim", V(17, 2, 0), (25, 25, 9), socket="head", rot=R(pitch=-90))

# ---- horse tack (greybox) and mounting
RIDE_POSE = "Driving_Loop"      # seated, arms forward: reads as holding the reins

def _bone_world(actor, bone):
    return actor.skeletal_mesh_component.get_socket_location(bone)

def _world_part(owner, bone, mesh, mat, loc, size, rot):
    """Spawn a greybox part at a world transform, then attach it to a horse bone keeping that world transform,
    so it rides along with the bone (bob, gallop) without needing the bone's local axes."""
    part = spawn_mesh(mesh, loc, rot)
    part.set_actor_scale3d(V(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    smc = part.static_mesh_component
    smc.set_material(0, M[mat])
    smc.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    part.attach_to_actor(owner, bone, unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                         unreal.AttachmentRule.KEEP_WORLD, False)
    part.set_folder_path(owner.get_folder_path())
    part.set_actor_label(owner.get_actor_label() + "_" + mesh.get_name())
    return part

def _heading(h):
    return h.get_actor_rotation().yaw + 90.0        # horse mesh faces +Y

def _off(base, yaw, f=0.0, z=0.0, side=0.0):
    fwd = unreal.MathLibrary.get_forward_vector(R(yaw=yaw))
    right = unreal.MathLibrary.get_right_vector(R(yaw=yaw))
    return V(base.x + fwd.x * f + right.x * side, base.y + fwd.y * f + right.y * side, base.z + z)

def give_tack(h, cloth_mat):
    """Saddle, saddle cloth (caparison), bridle and reins built around the horse's own bones."""
    yaw = _heading(h)
    torso = _bone_world(h, "Torso")
    head = _bone_world(h, "Head")
    rot = R(yaw=yaw)
    _world_part(h, "Torso", CUBE, cloth_mat, _off(torso, yaw, -8, 16), (85, 78, 40), rot)     # caparison
    _world_part(h, "Torso", CUBE, "MI_Wood", _off(torso, yaw, -8, 37), (55, 50, 10), rot)     # saddle seat
    _world_part(h, "Torso", CUBE, "MI_Wood", _off(torso, yaw, 16, 44), (8, 40, 16), rot)      # pommel
    _world_part(h, "Torso", CUBE, "MI_Wood", _off(torso, yaw, -32, 46), (8, 46, 20), rot)     # cantle
    _world_part(h, "Head", CUBE, "MI_Wood", _off(head, yaw, -6, -12), (24, 26, 6), rot)       # bridle band
    bit = _off(head, yaw, 30, -40)
    hands = _off(torso, yaw, 28, 68)
    for side in (-9, 9):
        a = _off(bit, yaw, side=side)
        b = _off(hands, yaw, side=side)
        mid = V((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2)
        length = unreal.MathLibrary.vector_distance(a, b)
        r = unreal.MathLibrary.make_rot_from_x(V(b.x - a.x, b.y - a.y, b.z - a.z))
        _world_part(h, "Neck", CUBE, "MI_Wood", mid, (length, 2, 2), r)                       # reins

def mount(rider, h):
    """Seat a rider on the saddle and attach him to the horse's Torso bone (moves, bobs and turns with it)."""
    pose = A(RIDE_POSE)
    pelvis_z = unreal.AnimationLibrary.get_bone_pose_for_time(pose, "pelvis", 0.0, False).translation.z
    yaw = _heading(h)
    torso = _bone_world(h, "Torso")
    seat = _off(torso, yaw, -6, 34)
    loc = V(seat.x, seat.y, seat.z - pelvis_z + 6)
    rider.set_actor_location_and_rotation(loc, R(yaw=yaw - 90.0), False, True)
    rider.attach_to_actor(h, "Torso", unreal.AttachmentRule.KEEP_WORLD, unreal.AttachmentRule.KEEP_WORLD,
                          unreal.AttachmentRule.KEEP_WORLD, False)
    log("mounted %s pelvis_z=%.1f seat_z=%.1f" % (rider.get_actor_label(), pelvis_z, seat.z))

def show_between(actor, ranges):
    """Visibility track: actor (and everything attached to it) visible only inside the given (start, end) ranges."""
    targets = [actor] + list(actor.get_attached_actors())
    for t_actor in targets:
        b = bind(t_actor)
        tr = b.add_track(unreal.MovieSceneVisibilityTrack)
        tr.set_property_name_and_path("bHidden", "bHidden")
        sec = tr.add_section()
        sec.set_range(0, fr(TOTAL))
        ch = sec.get_all_channels()[0]
        ch.add_key(unreal.FrameNumber(0), False)     # channel value = visible
        for a, e in ranges:
            ch.add_key(FN(a), True)
            if e < TOTAL:
                ch.add_key(FN(e), False)

# ---- palace cast
king_palace = character("King_Palace", "King", (-700, 0, 0), 0, "MI_King_Gold")
give_crown(king_palace)
servants = [character("Servant_%d" % i, "Civilians", pos, yaw, "MI_Servant_Grey")
            for i, (pos, yaw) in enumerate([((-610, 75, 0), -120), ((-610, -75, 0), 120), ((-790, 0, 0), 0)])]
palace_guards = []
for i, (x, y) in enumerate([(-300, 450), (-300, -450), (600, 450), (600, -450)]):
    g = character("PalaceGuard_%d" % i, "Soldiers", (x, y, 0), -90 if y > 0 else 90, "MI_Loyal_Blue")
    give_sword(g)
    palace_guards.append(g)

# ---- courtyard cast
COURT_HX = 3350
horse_court = horse("Horse_King_Courtyard", (COURT_HX, 0, 0), 0, "MI_Horse_White")
give_tack(horse_court, "MI_Banner_Blue")
rider_court = character("King_Rider_Courtyard", "King", (COURT_HX, 0, 0), 0, "MI_King_Gold")
give_crown(rider_court); give_sword(rider_court, gold=True)
court_soldiers = []
for r in range(4):
    for c, y in enumerate((-260, 260)):
        s = character("CourtSoldier_%d_%d" % (r, c), "Soldiers", (2900 - r * 260, y, 0), 0, "MI_Loyal_Blue")
        give_sword(s)
        if r == 0:
            give_back_banner(s, "MI_Banner_Blue")
        court_soldiers.append(s)

# ---- battlefield cast
horse_field = horse("Horse_King_Field", (12000, 0, 0), 0, "MI_Horse_White")
give_tack(horse_field, "MI_Banner_Blue")
rider_field = character("King_Rider_Field", "King", (12000, 0, 0), 0, "MI_King_Gold")
give_crown(rider_field); give_sword(rider_field, gold=True)
loyal, traitors = [], []
for r in range(5):
    for c, y in enumerate((-220, -440)):
        s = character("Loyal_%d_%d" % (r, c), "Soldiers/Loyal", (11600 - r * 260, y, 0), 0, "MI_Loyal_Blue")
        give_sword(s)
        if r == 0 and c == 0:
            give_back_banner(s, "MI_Banner_Blue")
        loyal.append(s)
    for c, y in enumerate((220, 440)):
        s = character("Traitor_%d_%d" % (r, c), "Soldiers/Traitors", (11600 - r * 260, y, 0), 0, "MI_Traitor_Blue")
        give_sword(s)
        if r == 0 and c == 0:
            give_back_banner(s, "MI_Banner_Blue")
        traitors.append(s)
general = character("General_Backstabber", "Soldiers", (11800, -120, 0), 0, "MI_General_DarkBlue")
give_sword(general)
enemies = []
for r in range(2):
    for c in range(7):
        y = (c - 3) * 320
        s = character("Enemy_%d_%d" % (r, c), "Soldiers/Enemy", (25000 + r * 300, y, 0), 180, "MI_Enemy_Red")
        give_sword(s)
        if r == 1 and c in (1, 5):
            give_back_banner(s, "MI_Banner_Red")
        enemies.append(s)
enemy_king = character("EnemyKing", "EnemyKing", (26500, 0, 0), 180, "MI_EnemyKing_DarkRed")
give_sword(enemy_king)
attach_part(enemy_king, CONE, "MI_EnemyKing_DarkRed", V(20, 2, 0), (27, 27, 24), socket="head", rot=R(pitch=-90))
horse_enemy = horse("Horse_EnemyKing", (26900, 400, 0), 180, "MI_Horse_Black")
give_tack(horse_enemy, "MI_Banner_Red")
mount(rider_court, horse_court)
mount(rider_field, horse_field)
king_duel = character("King_Duel", "King", (22000, -3200, 0), 0, "MI_King_Gold")
give_crown(king_duel); give_sword(king_duel, gold=True)

# ---- city cast
civilians = []
for i in range(14):
    civ = character("Civilian_%02d" % i, "Civilians", (3800 + (i % 4) * 140, CY + ((i * 97) % 500) - 250, 0), 180,
                    "MI_Civilian_Brown" if i % 3 else "MI_Servant_Grey")
    civilians.append(civ)

# smoke columns (animated by the sequence) and explosions
smoke = []
for j, (x, y, z) in enumerate(burning):
    for k in range(2):
        s = box("Smoke_%02d_%d" % (j, k), "VFX/Smoke", (x, y, z + 300), (300, 300, 300),
                "MI_Smoke_Dark" if k == 0 else "MI_Smoke_Grey", mesh=SPHERE)
        s.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        s.static_mesh_component.set_editor_property("cast_shadow", False)
        smoke.append((s, (x, y, z)))
dust = []
for i in range(6):
    d = box("Dust_%d" % i, "VFX/Dust", (12000, 0, 60), (400, 400, 120), "MI_Dust", mesh=SPHERE)
    d.static_mesh_component.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    d.static_mesh_component.set_editor_property("cast_shadow", False)
    dust.append(d)
explosions = []
boom = unreal.load_asset("/Niagara/DefaultAssets/Templates/Systems/SimpleExplosion")
if boom:
    for i, (x, y) in enumerate([(-600, CY + 820), (1500, CY - 820), (2900, CY + 820)]):
        ex = eas.spawn_actor_from_class(unreal.NiagaraActor, V(x, y, 600))
        nc = ex.get_component_by_class(unreal.NiagaraComponent)
        nc.set_asset(boom)
        nc.set_editor_property("auto_activate", False)
        ex.set_actor_scale3d(V(4, 4, 4))
        explosions.append(label(ex, "Explosion_%d" % i, "VFX/Fire"))

# titles
def title(name, text, loc, rot, size, color):
    t = eas.spawn_actor_from_class(unreal.TextRenderActor, V(*loc), R(rot[1], rot[2], rot[0]))
    tc = t.text_render
    tc.set_text(text)
    tc.set_editor_property("world_size", size)
    tc.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    tc.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    tc.set_editor_property("text_render_color", color)
    return label(t, name, "Titles")
title_main = title("Title_Main", "THE FALLEN KING", (650, 0, 520), (0, 0, 0), 130, unreal.Color(r=255, g=200, b=80, a=255))
title_sub = title("Title_Sub", "the last battle of the old king", (650, 0, 400), (0, 0, 0), 45, unreal.Color(r=230, g=230, b=230, a=255))
title_end = title("Title_End", "THE KINGDOM HAS FALLEN", (-200, CY - 300, 1500), (0, 0, -90), 160, unreal.Color(r=255, g=140, b=60, a=255))
title_end2 = title("Title_End2", "but the young prince escaped into the forest...", (-200, CY - 300, 1330), (0, 0, -90), 60,
                   unreal.Color(r=230, g=230, b=230, a=255))
log("cast placed: %d soldiers loyal, %d traitors, %d enemies, %d civilians" % (len(loyal), len(traitors), len(enemies), len(civilians)))

# ------------------------------------------------------------------ sequence
CIN = p("Cinematics")
delete_if_exists(CIN + "/" + SEQ_NAME)
seq = asset_tools.create_asset(SEQ_NAME, CIN, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
seq.set_display_rate(unreal.FrameRate(FPS, 1))
TOTAL = 118.0
seq.set_playback_start(0)
seq.set_playback_end(int(TOTAL * FPS))
TICK = seq.get_tick_resolution().numerator / max(1, seq.get_tick_resolution().denominator)

def fr(t):
    return int(round(t * FPS))

def FN(t):
    return unreal.FrameNumber(fr(t))

_bindings = {}
def bind(actor):
    key = actor.get_path_name()
    if key not in _bindings:
        _bindings[key] = seq.add_possessable(actor)
    return _bindings[key]

LIN = unreal.MovieSceneKeyInterpolation.LINEAR
CONST = unreal.MovieSceneKeyInterpolation.CONSTANT
AUTO = unreal.MovieSceneKeyInterpolation.AUTO

def move(actor, keys, yaw_offset=-90.0, interp=LIN):
    """keys: list of (t, (x,y,z), heading_deg[, 'cut']) ; heading 0 = +X. 'cut' = teleport (constant key)."""
    b = bind(actor)
    tr = b.add_track(unreal.MovieScene3DTransformTrack)
    sec = tr.add_section()
    sec.set_range(0, fr(TOTAL))
    ch = sec.get_all_channels()
    sc = actor.get_actor_scale3d()
    # frame numbers per key; the hold key before a cut must sit exactly one frame before it
    frames = [fr(k[0]) for k in keys]
    for idx in range(1, len(keys)):
        if len(keys[idx]) > 3 and keys[idx][3] == "cut" and frames[idx - 1] >= frames[idx]:
            frames[idx - 1] = frames[idx] - 1
    for idx, k in enumerate(keys):
        t, loc, hd = k[0], k[1], k[2]
        # a 'cut' key is a teleport: the key BEFORE it holds (constant), motion after it is normal
        nxt_cut = idx + 1 < len(keys) and len(keys[idx + 1]) > 3 and keys[idx + 1][3] == "cut"
        mode = CONST if nxt_cut else interp
        vals = [loc[0], loc[1], loc[2], 0.0, 0.0, hd + yaw_offset, sc.x, sc.y, sc.z]
        for i, v in enumerate(vals):
            ch[i].add_key(unreal.FrameNumber(frames[idx]), v, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, mode)
    return sec

def cam_move(actor, keys, interp=AUTO):
    """keys: (t, loc, look_at)"""
    b = bind(actor)
    tr = b.add_track(unreal.MovieScene3DTransformTrack)
    sec = tr.add_section()
    sec.set_range(0, fr(TOTAL))
    ch = sec.get_all_channels()
    for t, loc, tgt in keys:
        rot = unreal.MathLibrary.find_look_at_rotation(V(*loc), V(*tgt))
        vals = [loc[0], loc[1], loc[2], rot.roll, rot.pitch, rot.yaw, 1, 1, 1]
        for i, v in enumerate(vals):
            ch[i].add_key(FN(t), v, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, interp)

_anim_tracks = {}
def rate_of(r):
    tw = unreal.MovieSceneTimeWarpVariant()
    tw.set_fixed_play_rate(float(r))
    return tw
def play(actor, clips):
    """clips: list of (start, end, anim_name[, rate[, 'hold']]). 'hold' freezes on the clip's last frame."""
    b = bind(actor)
    key = actor.get_path_name()
    if key not in _anim_tracks:
        _anim_tracks[key] = b.add_track(unreal.MovieSceneSkeletalAnimationTrack)
    tr = _anim_tracks[key]
    for c in clips:
        s, e, name = c[0], c[1], c[2]
        rate = c[3] if len(c) > 3 else 1.0
        hold = len(c) > 4 and c[4] == "hold"
        anim = A(name)
        if not anim:
            continue
        sec = tr.add_section()
        sec.set_range(fr(s), fr(e))
        prm = sec.get_editor_property("params")
        prm.set_editor_property("animation", anim)
        if hold:
            prm.set_editor_property("play_rate", rate_of(0.0001))
            prm.set_editor_property("first_loop_start_frame_offset", unreal.FrameNumber(int(max(0.0, anim.get_play_length() - 0.05) * TICK)))
        else:
            prm.set_editor_property("play_rate", rate_of(rate))
        sec.set_editor_property("params", prm)
        sec.set_row_index(0)
        sec.set_range(fr(s), fr(e))      # play rate rescales the section; re-apply the intended range

def die(actor, t, end=TOTAL):
    L = A("Death01").get_play_length()
    play(actor, [(t, t + L, "Death01"), (t + L, end, "Death01", 1.0, "hold")])

def lerp(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))

# ================= OPENING CINEMATIC (0-34)
# king fitted with armour, then walks out
play(king_palace, [(0, 13, "Idle_Loop"), (13, 23, "Walk_Formal_Loop"), (23, 24, "Jump_Start", 1.33)])
move(king_palace, [(0, (-700, 0, 0), 0), (13, (-700, 0, 0), 0), (19, (200, 0, 0), 0),
                   (19.01, (2300, -230, 0), 0, "cut"), (23, (COURT_HX - 20, -190, 0), 60),
                   (24, (COURT_HX - 10, -60, 95), 10),
                   (24.04, (-20000, -20000, -3000), 0, "cut")])
play(servants[0], [(0, 13, "Interact", 0.8), (13, TOTAL, "Idle_Loop")])
play(servants[1], [(0, 13, "Interact", 0.6), (13, TOTAL, "Idle_Loop")])
play(servants[2], [(0, 13, "Idle_Talking_Loop"), (13, TOTAL, "Idle_Loop")])
for g in palace_guards:
    play(g, [(0, TOTAL, "Sword_Idle")])
# mounted king leads the army out of the gate
HW = 1.4
play(horse_court, [(0, 24, "Horse_Idle"), (24, TOTAL, "Horse_Walk", 1.1)])
move(horse_court, [(0, (COURT_HX, 0, 0), 0), (24, (COURT_HX, 0, 0), 0), (34, (COURT_HX + 2800, 0, 0), 0)])
SEAT = 112  # unused since riders attach to the horse   # rider actor height above the horse actor so the sitting pose rests on the horse's back
play(rider_court, [(0, TOTAL, RIDE_POSE)])
show_between(rider_court, [(24, TOTAL)])      # appears in the saddle as the walking king lands on it
for i, s in enumerate(court_soldiers):
    st = s.get_actor_location()
    play(s, [(0, 24.5 + 0.15 * i, "Sword_Idle"), (24.5 + 0.15 * i, TOTAL, "Walk_Loop", 1.7)])
    move(s, [(0, (st.x, st.y, 0), 0), (24.5 + 0.15 * i, (st.x, st.y, 0), 0), (34, (st.x + 2400, st.y, 0), 0)])

# ================= BEAT 1  THE BETRAYAL (34-52)
WALK_RATE = 1.8
KX0, KX1 = 12000, 16000            # king's march 34 -> 47
play(horse_field, [(0, 47, "Horse_Walk", HW), (47, 52, "Horse_Idle"), (52, 60, "Horse_Run", 1.2), (60, TOTAL, "Horse_Idle")])
move(horse_field, [(0, (KX0, 0, 0), 0), (34, (KX0, 0, 0), 0), (47, (KX1, 0, 0), 0), (48.5, (KX1 + 60, 0, 0), 160),
                   (51.5, (KX1 + 60, 0, 0), 160), (52.5, (KX1 + 100, 0, 0), 0), (60, (21300, 0, 0), 0), (64, (21500, 150, 0), 30)])
play(rider_field, [(0, TOTAL, RIDE_POSE)])
show_between(rider_field, [(0, 66)])          # dismounted for the duel
march = KX1 - KX0
for i, s in enumerate(loyal):
    st = s.get_actor_location()
    y = st.y
    p0 = (st.x, y, 0)
    p1 = (st.x + march, y, 0)
    # charge (52-60) then melee positions
    pair_y = -1300 + i * 290
    melee = (21600, pair_y, 0)
    play(s, [(0, 47, "Walk_Loop", WALK_RATE), (47, 52.6, "Sword_Idle"), (52.6, 60, "Sprint_Loop", 1.1),
             (60, 89 + i * 0.4, "Sword_Regular_Combo" if i % 2 == 0 else "Sword_Heavy_Combo")])
    move(s, [(0, p0, 0), (34, p0, 0), (47, p1, 0), (52.6, p1, 0), (60, melee, 0)])
    if i in (2, 7):
        die(s, 64 + i * 0.3)
    else:
        die(s, 89 + i * 0.4)
for i, s in enumerate(traitors):
    st = s.get_actor_location()
    p0 = (st.x, st.y, 0)
    p_stop = (st.x + (41 - 34) / (47 - 34) * march, st.y, 0)
    away = (p_stop[0] - 1500 - i * 120, st.y + 4200 + (i % 2) * 300, 0)
    play(s, [(0, 41 + 0.12 * i, "Walk_Loop", WALK_RATE), (41 + 0.12 * i, 42.2 + 0.12 * i, "Idle_Loop"),
             (42.2 + 0.12 * i, 56, "Walk_Loop", 1.5), (56, TOTAL, "Idle_FoldArms_Loop")])
    move(s, [(0, p0, 0), (34, p0, 0), (41 + 0.12 * i, p_stop, 0), (42.2 + 0.12 * i, p_stop, 120), (56, away, 120),
             (56.5, away, 200)])
# general marches with the loyal half and stays behind the king
gst = general.get_actor_location()
play(general, [(0, 47, "Walk_Loop", WALK_RATE), (47, 60, "Sword_Idle"), (60, 80, "Sword_Idle"),
               (84, 85.6, "Walk_Loop", 1.2), (85.6, 86.03, "Sword_Regular_A"), (86.03, 88, "Sword_Regular_A_Rec"),
               (88, TOTAL, "Idle_FoldArms_Loop")])
move(general, [(0, (gst.x, gst.y, 0), 0), (34, (gst.x, gst.y, 0), 0), (47, (gst.x + march, gst.y, 0), 0),
               (60, (20900, -500, 0), 0), (79.99, (20900, -500, 0), 0), (80, (21500, -3350, 0), 0, "cut"),
               (84, (21500, -3350, 0), 0), (85.6, (21950, -3240, 0), 0), (88, (21950, -3240, 0), 0)])
# dust kicked up behind the march
for i, d in enumerate(dust):
    off = -300 - i * 450
    move(d, [(0, (KX0 + off, (i % 2 - 0.5) * 500, 40), 0), (34, (KX0 + off, (i % 2 - 0.5) * 500, 40), 0),
             (47, (KX1 + off, (i % 2 - 0.5) * 500, 60), 0), (60, (21000 + off, (i % 2 - 0.5) * 900, 80), 0)], yaw_offset=0)

# ================= BEAT 2  CHARGE, BATTLE, DUEL (52-80)
for i, s in enumerate(enemies):
    st = s.get_actor_location()
    if i < len(loyal):
        pair_y = -1300 + i * 290
        target = (21780, pair_y, 0)
        clips = [(0, 53, "Sword_Idle"), (53, 60, "Jog_Fwd_Loop", 1.2),
                 (60, 89 + i * 0.4, "Sword_Block" if i % 2 == 0 else "Sword_Regular_B")]
        play(s, clips)
        move(s, [(0, (st.x, st.y, 0), 180), (53, (st.x, st.y, 0), 180), (60, target, 180)])
        if i in (0, 4, 6, 9):
            die(s, 63 + i * 0.25)
        else:
            play(s, [(89 + i * 0.4, 89.43 + i * 0.4, "Sword_Regular_A"), (89.43 + i * 0.4, TOTAL, "Sword_Idle")])
    else:
        play(s, [(0, 53, "Sword_Idle"), (53, 60, "Jog_Fwd_Loop", 1.2), (60, TOTAL, "Sword_Idle")])
        move(s, [(0, (st.x, st.y, 0), 180), (53, (st.x, st.y, 0), 180), (60, (22400, -300 + (i - 10) * 300, 0), 180)])
# duel
play(enemy_king, [(0, 66, "Sword_Idle"), (66, 69, "Sword_Block"), (69, 73.33, "Sword_Heavy_Combo"), (73.33, 76, "Sword_Block"),
                  (76, 77.2, "Sword_Block"), (77.2, 80.9, "Sword_Regular_B"), (80.9, 81.73, "Hit_Knockback"),
                  (81.73, TOTAL, "Crouch_Idle_Loop")])
move(enemy_king, [(0, (26500, 0, 0), 180), (63.99, (26500, 0, 0), 180), (64, (22320, -3200, 0), 180, "cut"),
                  (80.9, (22320, -3200, 0), 180), (81.73, (22470, -3200, 0), 180)])
play(horse_enemy, [(0, TOTAL, "Horse_Idle")])
play(king_duel, [(0, 66, "Sword_Idle"), (66, 69, "Sword_Regular_Combo"), (69, 73.33, "Sword_Block"),
                 (73.33, 77.33, "Sword_Heavy_Combo"), (77.33, 80, "Sword_Regular_Combo"), (80, 80.9, "Sword_Regular_C"),
                 (80.9, 82.5, "Sword_Idle"), (82.5, 84, "Walk_Loop"), (84, 86.0, "Sword_Attack", 0.6),
                 (86.0, 86.33, "Hit_Chest")])
die(king_duel, 86.33)
move(king_duel, [(0, (-20000, -20000, -3000), 0), (65.99, (-20000, -20000, -3000), 0, "cut"),
                 (66, (22000, -3200, 0), 0, "cut"), (82.5, (22000, -3200, 0), 0), (84, (22160, -3200, 0), 0)])

# ================= BEAT 4  CITY (96-118)
for i, c in enumerate(civilians):
    st = c.get_actor_location()
    t0 = 96 + (i % 7) * 0.9
    run = "Sprint_Loop" if i % 2 == 0 else "Jog_Fwd_Loop"
    lane = CY + ((i * 131) % 560) - 280
    play(c, [(0, t0, "Idle_Loop"), (t0, TOTAL, run, 1.0 if run == "Sprint_Loop" else 1.3)])
    speed = 520 if run == "Sprint_Loop" else 380
    end_x = 3800 - speed * (TOTAL - t0)
    move(c, [(0, (3800 + (i % 4) * 160, lane, 0), 180), (t0, (3800 + (i % 4) * 160, lane, 0), 180),
             (TOTAL, (end_x, lane + ((-1) ** i) * 120, 0), 180)])
for j, (s, (x, y, z)) in enumerate(smoke):
    ph = (j * 0.37) % 1.0
    move(s, [(0, (x, y, z + 300), 0), (96, (x, y, z + 300 + 400 * ph), 0),
             (TOTAL, (x + 300, y - 200, z + 2600 + 600 * ph), 0)], yaw_offset=0)
    sec_ch = None
# scale smoke up over time (re-key scale channels)
for j, (s, (x, y, z)) in enumerate(smoke):
    b = bind(s)
    for tr in b.get_tracks():
        if isinstance(tr, unreal.MovieScene3DTransformTrack):
            ch = tr.get_sections()[0].get_all_channels()
            for i in (6, 7, 8):
                ch[i].add_key(FN(96), 2.5 + (j % 3) * 0.5, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, LIN)
                ch[i].add_key(FN(TOTAL), 9.0 + (j % 3), 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, LIN)

# niagara explosions (life cycle track)
for i, ex in enumerate(explosions):
    try:
        nc = ex.get_component_by_class(unreal.NiagaraComponent)
        cb = seq.add_possessable(nc)
        tr = cb.add_track(unreal.MovieSceneNiagaraSystemTrack)
        sec = tr.add_section()
        t = [101.5, 105.0, 109.0][i]
        sec.set_range(fr(t), fr(t + 3))
    except Exception as e:
        log("explosion track: %s" % e)

# titles move out of view after the opening title
move(title_main, [(0, (650, 0, 520), 0), (5.5, (650, 0, 520), 0), (6.5, (650, 0, 1500), 0)], yaw_offset=0)
move(title_sub, [(0, (650, 0, 400), 0), (5.5, (650, 0, 400), 0), (6.5, (650, 0, 1500), 0)], yaw_offset=0)

# sun: day for the palace and battle, blood-red dusk for the fall of the kingdom
try:
    sun_comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sb = seq.add_possessable(sun_comp)
    it = sb.add_track(unreal.MovieSceneFloatTrack)
    it.set_property_name_and_path("Intensity", "Intensity")
    isec = it.add_section(); isec.set_range(0, fr(TOTAL))
    ich = isec.get_all_channels()[0]
    for t, v, m in [(0, 6.0, CONST), (79.9, 6.0, LIN), (89, 2.5, CONST), (95.99, 2.5, CONST), (96, 1.6, CONST)]:
        ich.add_key(FN(t), v, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, m)
    ct = sb.add_track(unreal.MovieSceneColorTrack)
    ct.set_property_name_and_path("LightColor", "LightColor")
    csec = ct.add_section(); csec.set_range(0, fr(TOTAL))
    cch = csec.get_all_channels()   # R G B A
    for t, col, m in [(0, (1.0, 0.94, 0.86), CONST), (79.9, (1.0, 0.94, 0.86), LIN), (89, (1.0, 0.6, 0.45), CONST),
                      (95.99, (1.0, 0.6, 0.45), CONST), (96, (1.0, 0.32, 0.15), CONST)]:
        for i in range(3):
            cch[i].add_key(FN(t), col[i], 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, m)
        cch[3].add_key(FN(t), 1.0, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, m)
    rt = sb.add_track(unreal.MovieScene3DTransformTrack)
    rsec = rt.add_section(); rsec.set_range(0, fr(TOTAL))
    rch = rsec.get_all_channels()
    for t, pitch, m in [(0, -38, CONST), (95.99, -38, CONST), (96, -8, CONST)]:
        for i, v in enumerate([0, 0, 2000, 0, pitch, 35, 1, 1, 1]):
            rch[i].add_key(FN(t), v, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, m)
except Exception as e:
    log("sun tracks: %s" % e)
try:
    skb = seq.add_possessable(sky.get_component_by_class(unreal.SkyLightComponent))
    st_ = skb.add_track(unreal.MovieSceneFloatTrack)
    st_.set_property_name_and_path("Intensity", "Intensity")
    ss_ = st_.add_section(); ss_.set_range(0, fr(TOTAL))
    sch = ss_.get_all_channels()[0]
    for t, v in [(0, 0.12), (18.99, 0.12), (19, 1.0), (95.99, 1.0), (96, 0.03)]:
        sch.add_key(FN(t), v, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, CONST)
except Exception as e:
    log("skylight track: %s" % e)

# ------------------------------------------------------------------ cameras and cuts
def camera(name, focal=35.0):
    c = eas.spawn_actor_from_class(unreal.CineCameraActor, V(0, 0, 0))
    cc = c.get_cine_camera_component()
    cc.set_editor_property("current_focal_length", focal)
    fs = cc.get_editor_property("focus_settings")
    fs.set_editor_property("focus_method", unreal.CameraFocusMethod.DISABLE)
    cc.set_editor_property("focus_settings", fs)
    return label(c, name, "Cameras")

def at(actor_xy, z=150):
    return (actor_xy[0], actor_xy[1], z)

shots = []
def shot(name, t0, t1, keys, focal=35.0):
    c = camera(name, focal)
    cam_move(c, keys)
    shots.append((t0, t1, c))

# Opening
shot("CAM_01_Title", 0, 7, [(0, (1450, 0, 420), (300, 0, 420)), (7, (900, 0, 360), (-700, 0, 200))], 28)
shot("CAM_02_Armour", 7, 13, [(7, (-330, 300, 190), (-700, 0, 140)), (13, (-400, 230, 170), (-700, 0, 140))], 38)
shot("CAM_03_WalkOut", 13, 19, [(13, (-450, -380, 170), (-700, 0, 140)), (19, (420, -380, 170), (220, 0, 140))], 30)
shot("CAM_04_Courtyard", 19, 24, [(19, (3900, -1500, 380), (2600, -200, 120)), (24, (3800, -1150, 300), (3330, -60, 150))], 30)
shot("CAM_05_GateExit", 24, 34, [(24, (6900, 700, 260), (5400, 0, 200)), (34, (7400, 600, 240), (6600, 0, 170))], 24)
# Beat 1
shot("CAM_06_MarchWide", 34, 41, [(34, (13500, -2600, 900), (11600, 0, 100)), (41, (15500, -2300, 700), (13800, 0, 100))], 24)
shot("CAM_07_Split", 41, 48, [(41, (13000, -1300, 700), (14300, 200, 60)), (48, (13400, -1700, 900), (14700, 1500, 60))], 22)
shot("CAM_08_KingLooksBack", 48, 50.5, [(48, (KX1 - 480, -260, 300), (KX1 + 60, 0, 230)), (50.5, (KX1 - 430, -240, 290), (KX1 + 60, 0, 230))], 40)
shot("CAM_09_TraitorsLeave", 50.5, 52, [(50.5, (KX1 + 250, -150, 280), (13600, 3600, 100)), (52, (KX1 + 250, -150, 280), (13400, 3900, 100))], 35)
# Beat 2
shot("CAM_10_Charge", 52, 60, [(52, (16300, -1000, 180), (16300, 0, 150)), (60, (20900, -1100, 200), (21400, 0, 150))], 24)
shot("CAM_11_Melee", 60, 66, [(60, (22600, 900, 500), (21700, -400, 100)), (66, (22500, 700, 420), (21700, -500, 100))], 26)
shot("CAM_12_DuelA", 66, 73, [(66, (22160, -3750, 180), (22160, -3200, 130)), (73, (22100, -3700, 190), (22160, -3200, 130))], 30)
shot("CAM_13_DuelB", 73, 80, [(73, (21650, -2900, 210), (22320, -3200, 130)), (80, (21750, -2850, 200), (22320, -3200, 120))], 32)
# Beat 3
shot("CAM_14_Victory", 80, 84.5, [(80, (22750, -2850, 130), (22100, -3200, 150)), (84.5, (22700, -2900, 120), (22160, -3200, 170))], 35)
shot("CAM_15_Backstab", 84.5, 89, [(84.5, (22100, -3750, 160), (22000, -3220, 140)), (89, (22150, -3700, 140), (22000, -3220, 60))], 40)
shot("CAM_16_Massacre", 89, 96, [(89, (20500, -2600, 700), (21700, -300, 50)), (96, (20200, -3000, 1100), (21700, -300, 50))], 24)
# Beat 4
shot("CAM_17_Street", 96, 104, [(96, (-3900, CY + 120, 260), (2500, CY, 300)), (104, (-3600, CY + 100, 230), (2500, CY, 320))], 24)
shot("CAM_18_LowRun", 104, 110, [(104, (-1200, CY - 250, 50), (1500, CY + 200, 300)), (110, (-1800, CY - 250, 60), (1500, CY + 300, 500))], 20)
shot("CAM_19_FallCrane", 110, 118, [(110, (-200, CY - 3200, 500), (-200, CY, 700)), (118, (-200, CY - 3800, 1500), (-200, CY, 1350))], 24)

cut_track = seq.add_track(unreal.MovieSceneCameraCutTrack)
for t0, t1, c in shots:
    b = bind(c)
    sec = cut_track.add_section()
    sec.set_range(fr(t0), fr(t1))
    bid = None
    for fn in (lambda: seq.get_binding_id(b), lambda: seq.get_portable_binding_id(seq, b),
               lambda: unreal.MovieSceneSequenceExtensions.get_binding_id(seq, b)):
        try:
            bid = fn()
            break
        except Exception:
            pass
    sec.set_camera_binding_id(bid)

# fades
fade = seq.add_track(unreal.MovieSceneFadeTrack)
fs_ = fade.add_section()
fs_.set_range(0, fr(TOTAL))
fch = fs_.get_all_channels()[0]
for t, v in [(0, 1.0), (2.0, 0.0), (33.3, 0.0), (34, 1.0), (34.6, 0.0), (51.7, 0.0), (52, 0.6), (52.3, 0.0),
             (93.5, 0.0), (95.8, 1.0), (96.6, 0.0), (116.5, 0.0), (118, 1.0)]:
    fch.add_key(FN(t), v, 0.0, unreal.MovieSceneTimeUnit.DISPLAY_RATE, LIN)

# ------------------------------------------------------------------ auto-play actor
lsa = eas.spawn_actor_from_class(unreal.LevelSequenceActor, V(0, 0, 0))
lsa.set_sequence(seq)
ps = lsa.get_editor_property("playback_settings")
ps.set_editor_property("auto_play", True)
lsa.set_editor_property("playback_settings", ps)
label(lsa, "LS_FallenKing_Demo_Player", "Cinematics")

unreal.EditorAssetLibrary.save_loaded_asset(seq)
ok = unreal.EditorLoadingAndSavingUtils.save_map(WORLD, MAP)
log("map saved: %s" % ok)
save_dir(ROOT)
log("sequence: %d bindings, %d shots, length %.0fs" % (len(_bindings), len(shots), TOTAL))
log("step 3 done")
