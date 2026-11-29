"""Probe the UE 5.8 Python API for authoring animation sequences."""
import unreal
def log(m):
    unreal.log("FK> " + str(m))
for cls in ["AnimSequence", "AnimSequenceBase", "AnimDataController", "AnimSequenceFactory", "AnimPose", "AnimPoseExtensions"]:
    c = getattr(unreal, cls, None)
    if c is None:
        log("%s: MISSING" % cls)
        continue
    names = [m for m in dir(c) if not m.startswith("_") and any(k in m.lower() for k in
             ("controller", "bone", "key", "frame", "track", "skeleton", "bracket", "notify", "number", "pose", "rate"))]
    log("%s: %s" % (cls, ", ".join(names)[:1500]))
for fn in ["set_bone_track_keys", "add_bone_curve", "add_bone_track", "set_frame_rate", "set_number_of_frames",
           "open_bracket", "close_bracket", "initialize_model", "set_play_length"]:
    f = getattr(unreal.AnimDataController, fn, None) if hasattr(unreal, "AnimDataController") else None
    log("AnimDataController.%s: %s" % (fn, (f.__doc__ or "")[:300].replace("\n", " ") if f else None))
a = unreal.load_asset("/Game/FallenKing/Animations/Quaternius/A_Idle_Loop")
for attr in ["controller", "get_controller"]:
    try:
        v = getattr(a, attr)
        v = v() if callable(v) else v
        log("anim.%s -> %s" % (attr, v))
    except Exception as e:
        log("anim.%s failed: %s" % (attr, e))
try:
    log("get_editor_property controller -> %s" % a.get_editor_property("controller"))
except Exception as e:
    log("get_editor_property controller failed: %s" % e)
