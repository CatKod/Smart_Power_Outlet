import json
import pathlib
import subprocess
import sys

EASYEDA = r"C:\Users\kimvi\.local\bin\easyeda.exe"
DOC_POWER = "bb0f859a2f4ff512"

# Load resolved library UUIDs
raw = pathlib.Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\lcsc_resolved.json").read_text(encoding="utf-8-sig")
data = json.loads(raw[raw.find("{"):])
PARTS = {it["lcsc"]: (it["libraryUuid"], it["uuid"]) for it in data["result"]["components"]}

def run(args, check=True):
    cmd = [EASYEDA] + args
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = (p.stdout or "").strip()
    if check and p.returncode != 0:
        print(f"WARN cmd={args} rc={p.returncode}: {txt[:300]} | {(p.stderr or '')[:200]}", file=sys.stderr)
    return p.returncode, txt

def place(des, lcsc, x, y, rot=0):
    lib, uuid = PARTS[lcsc]
    args = ["sch", "place", "--doc", DOC_POWER, "--lib", lib, "--uuid", uuid, "--x", str(x), "--y", str(y), "--designator", des]
    if rot:
        args += ["--rotation", str(rot)]
    rc, txt = run(args)
    ok = '"ok": true' in txt or '"ok":true' in txt
    print(f"PLACE {des:6s} ({lcsc}) @ ({x},{y}) rot={rot} -> {'OK' if ok else 'ERR'}")
    if not ok:
        print("  ", txt[:250])

# Clean placement layout (A4 Y-up, safe area X [60..1100], Y [230..740])
# Left -> Right Power Flow (matches reference PDF Power Supply.SchDoc)
placements = [
    # AC 220V Input & Protection
    ("J1",   "C557652",   140, 560, 0),    # XY301V-A-5.0-3P (L, N, PE)
    ("F1",   "C22447836", 270, 590, 0),    # SCT520PT16A250V Fuse 16A
    ("RV1",  "C1527439",  370, 540, 90),   # MOV-14D471K

    # AC-DC Isolated Converter (HLK-5M05: 5V / 1.0A / 5W)
    ("PS1",  "C917669",   500, 560, 0),    # HLK-5M05

    # USB-C 5V Diode OR-ing into +5V rail
    ("D9",   "C437199",   500, 380, 0),    # 1N5819 Schottky (USB_VBUS -> +5V)

    # +5V Filter Caps (1206)
    ("C1",   "C13585",    640, 520, 90),   # 10uF 1206 (+5V)
    ("C2",   "C24497",    690, 520, 90),   # 100nF 1206 (+5V)

    # LDO 3.3V (AMS1117-3.3)
    ("U3",   "C2992570",  810, 560, 0),    # AMS1117-3.3

    # +3V3 Output Filter Caps (1206)
    ("C3",   "C13585",    930, 520, 90),   # 10uF 1206 (+3V3)
    ("C4",   "C24497",    980, 520, 90),   # 100nF 1206 (+3V3)

    # Power Indicator LED (+3V3, 1206)
    ("R_PWR", "C114944",  1050, 560, 90),  # 330R 1206
    ("LED_PWR", "C125086", 1050, 480, 90), # Red LED 1206
]

print("=== Placing POWER_SUPPLY components ===")
for args in placements:
    place(*args)

print("=== Saving POWER_SUPPLY ===")
rc, txt = run(["sch", "save", "--doc", DOC_POWER])
print("SAVE:", "OK" if '"saved": true' in txt or '"saved":true' in txt else txt[:200])
