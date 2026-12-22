import json
import pathlib
import subprocess

EASYEDA = r"C:\Users\kimvi\.local\bin\easyeda.exe"
BASE = pathlib.Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs")

raw = (BASE / "lcsc_resolved.json").read_text(encoding="utf-8-sig")
data = json.loads(raw[raw.find("{"):])
PARTS = {it["lcsc"]: (it["libraryUuid"], it["uuid"]) for it in data["result"]["components"]}

def call_json(args):
    p = subprocess.run([EASYEDA] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = p.stdout or ""
    idx = txt.find("{")
    if idx < 0:
        return {"ok": False, "raw": txt[:300], "err": (p.stderr or "")[:200]}
    try:
        return json.loads(txt[idx:])
    except Exception as e:
        return {"ok": False, "parseErr": str(e), "raw": txt[:300]}

# 1. Place Q2 if still missing on RELAY_3CH
relay_doc = "d2bbca3a0eaea884"
rl = call_json(["sch", "list", "--doc", relay_doc])
comps = rl.get("result", {}).get("components", [])
has_q2 = any(c.get("designator") == "Q2" for c in comps)
if not has_q2:
    lib, uuid = PARTS["C2150"]
    res = call_json(["sch", "place", "--doc", relay_doc, "--lib", lib, "--uuid", uuid, "--x", "530", "--y", "450", "--designator", "Q2"])
    print("PLACE Q2:", res.get("ok"), res.get("error", ""))
    sv = call_json(["sch", "save", "--doc", relay_doc])
    print("SAVE RELAY_3CH:", sv.get("ok"))
else:
    print("Q2 already exists")

# 2. Check U9 on COMM_AND_I2C — make sure it has designator U9 and isn't blank
# Also dump ALL components & designators across 4 sheets
sheets = {
    "POWER_SUPPLY": "bb0f859a2f4ff512",
    "COMM_AND_I2C": "d57a17365c4242e4",
    "RELAY_3CH":    "d2bbca3a0eaea884",
    "MCU_ESP32S3":  "7688e5268dd3ee50",
}

summary = {}
for name, doc in sheets.items():
    lst = call_json(["sch", "list", "--doc", doc])
    cs = [c for c in lst.get("result", {}).get("components", []) if c.get("componentType") != "sheet"]
    summary[name] = [
        {
            "designator": c.get("designator"),
            "name": c.get("name"),
            "primitiveId": c.get("primitiveId"),
            "x": c.get("x"),
            "y": c.get("y"),
            "rotation": c.get("rotation"),
        }
        for c in cs
    ]
    print(f"SHEET {name:14s}: {len(cs)} components")
    bad = [c["designator"] for c in summary[name] if not c["designator"]]
    if bad:
        print(f"  WARNING blank designators: {len(bad)}")

(BASE / "sheets_components.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
print("Saved sheets_components.json!")
