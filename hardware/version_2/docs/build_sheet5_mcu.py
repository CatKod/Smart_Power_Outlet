import json
import pathlib
import subprocess
import sys

EASYEDA = r"C:\Users\kimvi\.local\bin\easyeda.exe"
DOC_MCU = "7688e5268dd3ee50"

raw = pathlib.Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\lcsc_resolved.json").read_text(encoding="utf-8-sig")
data = json.loads(raw[raw.find("{"):])
PARTS = {it["lcsc"]: (it["libraryUuid"], it["uuid"]) for it in data["result"]["components"]}

def run(args):
    p = subprocess.run([EASYEDA] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "").strip()

def place(des, lcsc, x, y, rot=0):
    lib, uuid = PARTS[lcsc]
    args = ["sch", "place", "--doc", DOC_MCU, "--lib", lib, "--uuid", uuid, "--x", str(x), "--y", str(y), "--designator", des]
    if rot:
        args += ["--rotation", str(rot)]
    rc, txt = run(args)
    ok = '"ok": true' in txt or '"ok":true' in txt
    print(f"PLACE {des:10s} ({lcsc}) @ ({x},{y}) rot={rot} -> {'OK' if ok else 'ERR'}")
    if not ok:
        print("  ", txt[:220])

placements = [
    # --- Center: ESP32-S3-WROOM-1-N16R8 ---
    ("U1",        "C2913202",  460, 500, 0),   # ESP32-S3-WROOM-1-N16R8

    # --- Left: Bypass caps + EN/BOOT RC + Buttons (all 1206!) ---
    ("C11",       "C13585",    140, 620, 90),  # 10uF 1206 (+3V3)
    ("C12",       "C24497",    190, 620, 90),  # 100nF 1206 (+3V3)
    ("R7",        "C132649",   140, 500, 90),  # 10k 1206 (EN pull-up)
    ("C13",       "C24497",    195, 480, 90),  # 100nF 1206 (EN delay)
    ("SW2",       "C720477",   140, 400, 0),   # RESET button (EN)
    ("R14",       "C132649",   140, 310, 90),  # 10k 1206 (IO0 pull-up)
    ("SW1",       "C720477",   140, 240, 0),   # BOOT button (IO0)

    # --- Right: 3-Row 2.54mm GPIO Expansion Header (3x16) [NEW v2] ---
    ("J_EXP_SIG", "C22465876", 820, 500, 0),   # Row 1: 16 unused GPIOs
    ("J_EXP_GND", "C22465876", 940, 500, 0),   # Row 2: GND x16
    ("J_EXP_3V3", "C22465876", 1060, 500, 0),  # Row 3: +3V3 x16
]

print("=== Placing MCU_ESP32S3 components ===")
for args in placements:
    place(*args)

print("=== Saving MCU_ESP32S3 ===")
rc, txt = run(["sch", "save", "--doc", DOC_MCU])
print("SAVE:", "OK" if '"saved": true' in txt or '"saved":true' in txt else txt[:200])
