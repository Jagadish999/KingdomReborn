import unreal
c = unreal.ExponentialHeightFogComponent
unreal.log("FK> fog props: " + ", ".join(m for m in dir(c) if "fog" in m.lower() or "inscatter" in m.lower() or "luminance" in m.lower()))
