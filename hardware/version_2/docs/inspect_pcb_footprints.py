import json, pathlib

d = json.loads(pathlib.Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\pcb1_imported.json").read_text(encoding="utf-8"))
print("TOP KEYS:", list(d.keys()))
comps = d.get("components", [])
print("COUNT:", len(comps))
if comps:
    print("SAMPLE KEYS:", list(comps[0].keys()))
    print("SAMPLE[0]:", json.dumps(comps[0], indent=1)[:600])

key_set = {"J1","J2","F1","RV1","PS1","K1","U1","U2","U3","U9","TC1","D_ESD","CN1B","J9","J_I2C","J_EXP_SIG","SW1","Q1","D1","D9","C1","R_OP1","LED_R1"}
print("\n=== KEY FOOTPRINTS (mm, 1mm = 39.3701 mil) ===")
for c in sorted(comps, key=lambda x: str(x.get("designator") or "")):
    des = c.get("designator") or "?"
    if des in key_set:
        bb = c.get("bbox") or {}
        cx, cy = c.get("x", 0), c.get("y", 0)
        if bb:
            w = round((bb.get("maxX", 0) - bb.get("minX", 0)) / 39.3701, 1)
            h = round((bb.get("maxY", 0) - bb.get("minY", 0)) / 39.3701, 1)
            ox = round(((bb.get("minX", 0) + bb.get("maxX", 0)) / 2 - cx) / 39.3701, 1)
            oy = round(((bb.get("minY", 0) + bb.get("maxY", 0)) / 2 - cy) / 39.3701, 1)
        else:
            w = h = ox = oy = "?"
        pads = [(p.get("number") or p.get("padNumber"), p.get("net"), round((p.get("x", 0) - cx) / 39.3701, 1), round((p.get("y", 0) - cy) / 39.3701, 1)) for p in (c.get("pads") or [])[:6]]
        fp = c.get("footprintName") or c.get("footprint") or ""
        print(f"{des:10s} rot={c.get('rotation',0):3} size={w}x{h}mm ctrOff=({ox},{oy}) fp={str(fp)[:24]:24s} pads={pads}")
