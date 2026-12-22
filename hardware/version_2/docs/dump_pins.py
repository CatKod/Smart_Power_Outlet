import json, pathlib, subprocess

EASYEDA = r"C:\Users\kimvi\.local\bin\easyeda.exe"
BASE = pathlib.Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs")

sheets = [
    ("POWER_SUPPLY", "bb0f859a2f4ff512"),
    ("COMM_AND_I2C", "d57a17365c4242e4"),
    ("RELAY_3CH",    "d2bbca3a0eaea884"),
    ("MCU_ESP32S3",  "7688e5268dd3ee50"),
]

all_pins = {}
lines = []
for name, doc in sheets:
    p = subprocess.run([EASYEDA, "sch", "list", "--doc", doc, "--include-pins"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = p.stdout or ""
    idx = txt.find("{")
    data = json.loads(txt[idx:])
    comps = [c for c in data.get("result", {}).get("components", []) if c.get("componentType") != "sheet"]
    all_pins[name] = {}
    lines.append(f"=== {name} ({len(comps)} comps) ===")
    for c in sorted(comps, key=lambda x: str(x.get("designator") or "")):
        des = c.get("designator") or "?"
        pins = c.get("pins") or []
        all_pins[name][des] = [{"num": pn.get("pinNumber"), "name": pn.get("pinName"), "x": pn.get("x"), "y": pn.get("y")} for pn in pins]
        if len(pins) <= 20:
            ps = ", ".join(f"{pn.get('pinNumber')}:{pn.get('pinName')}" for pn in pins)
            lines.append(f"  {des:10s} ({c.get('name','')}) -> {ps}")
        else:
            ps = ", ".join(f"{pn.get('pinNumber')}:{pn.get('pinName')}" for pn in pins)
            lines.append(f"  {des:10s} ({len(pins)} pins) -> {ps}")

(BASE / "all_pins.json").write_text(json.dumps(all_pins, indent=1, ensure_ascii=False), encoding="utf-8")
(BASE / "all_pins_summary.txt").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines[:40]))
print(f"... saved full summary ({len(lines)} lines) to all_pins_summary.txt")
