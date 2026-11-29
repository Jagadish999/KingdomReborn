import sys, unreal
sys.path.insert(0, unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()) + "Tools/Build")
from fk_common import *
seq = load(p("Cinematics/LS_FallenKing_Demo"))
for b in seq.get_bindings():
    name = str(b.get_display_name())
    if "Horse_King_Field" in name or "King_Rider_Field" in name:
        log("binding %s tracks=%s" % (name, [t.get_class().get_name() for t in b.get_tracks()]))
        for t in b.get_tracks():
            for sec in t.get_sections():
                if isinstance(t, unreal.MovieScene3DTransformTrack):
                    ch = sec.get_all_channels()
                    xs = [(k.get_time().frame_number.value / 30.0, round(k.get_value(), 0)) for k in ch[0].get_keys()]
                    log("  X keys: %s" % xs)
                    log("  Z keys: %s" % [(k.get_time().frame_number.value / 30.0, round(k.get_value(), 0)) for k in ch[2].get_keys()])
                    log("  scale keys: %s" % [round(k.get_value(), 2) for k in ch[6].get_keys()][:3])
                else:
                    try:
                        prm = sec.get_editor_property("params")
                        log("  anim %s %.1f-%.1f" % (prm.get_editor_property("animation").get_name(),
                            sec.get_start_frame() / 30.0, sec.get_end_frame() / 30.0))
                    except Exception as e:
                        log("  section %s" % e)
