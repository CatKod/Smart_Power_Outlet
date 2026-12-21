import json
import pathlib
import subprocess
import sys

EASYEDA = r"C:\Users\kimvi\.local\bin\easyeda.exe"
DOC_COMM = "d57a17365c4242e4"

raw = pathlib.Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\lcsc_resolved.json").read_text(encoding="utf-8-sig")
data = json.loads(raw[raw.find("{"):])
PARTS = {it["lcsc"]: (it["libraryUuid"], it["uuid"]) for it in data["result"]["components"]}

def run(args):
    p = subprocess.run([EASYEDA] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "").strip()

def place(des, lcsc, x, y, rot=0):
    lib, uuid = PARTS[lcsc]
    args = ["sch", "place", "--doc", DOC_COMM, "--lib", lib, "--uuid", uuid, "--x", str(x), "--y", str(y), "--designator", des]
    if rot:
        args += ["--rotation", str(rot)]
    rc, txt = run(args)
    ok = '"ok": true' in txt or '"ok":true' in txt
    print(f"PLACE {des:8s} ({lcsc}) @ ({x},{y}) rot={rot} -> {'OK' if ok else 'ERR'}")
    if not ok:
        print("  ", txt[:220])

placements = [
    # --- Zone A (Top Left): USB-C + ESD + CC Resistors + Series R ---
    ("TC1",    "C2927038", 160, 620, 0),   # USB-TYPE-C-018
    ("D_ESD",  "C323793",  320, 620, 0),   # USBLC6-2SC6
    ("R9",     "C163372",  240, 520, 90),  # 5.1k 1206 (CC1)
    ("R10",    "C163372",  285, 520, 90),  # 5.1k 1206 (CC2)
    ("R8",     "C114943",  420, 635, 0),   # 22R 1206 (USB_DP)
    ("R11",    "C114943",  420, 600, 0),   # 22R 1206 (USB_DN)
    ("C8",     "C13585",   240, 695, 90),  # 10uF 1206 (VBUS)

    # --- Zone B (Top Center/Right): CH340C + Auto-Reset + Debug UART0 ---
    ("U9",     "C84681",   580, 610, 0),   # CH340C
    ("C9",     "C24497",   580, 710, 90),  # 100nF 1206 (CH340C VCC)
    ("C10",    "C24497",   640, 710, 90),  # 100nF 1206 (CH340C V3)
    ("Q9",     "C2150",    760, 640, 0),   # S8050 Auto-reset EN
    ("Q10",    "C2150",    760, 550, 0),   # S8050 Auto-reset IO0
    ("R12",    "C132649",  700, 640, 0),   # 10k 1206
    ("R13",    "C132649",  700, 550, 0),   # 10k 1206
    ("J9",     "C18077874", 960, 610, 0),  # BX-XH2.54-4PWT Debug UART0

    # --- Zone C (Bottom Left): PZEM-004T 4P + BSS138 Level Shifter ---
    ("CN1B",   "C430444",  160, 350, 0),   # DB2EV-5.08-4P-BK (PZEM)
    ("Q_LV1",  "C3015220", 360, 390, 0),   # BSS138 (TX)
    ("Q_LV2",  "C3015220", 360, 300, 0),   # BSS138 (RX)
    ("R3",     "C137262",  310, 420, 90),  # 4.7k 1206
    ("R4",     "C137262",  415, 420, 90),  # 4.7k 1206
    ("R5",     "C137262",  310, 330, 90),  # 4.7k 1206
    ("R6",     "C137262",  415, 330, 90),  # 4.7k 1206

    # --- Zone D (Bottom Right, above title block): I2C 1x4 Expansion [NEW v2] ---
    ("J_I2C",  "C2691448", 960, 350, 0),   # PZ254V-11-04P (3V3/GND/SDA/SCL)
    ("R_SDA",  "C137262",  860, 375, 90),  # 4.7k 1206 (SDA pull-up)
    ("R_SCL",  "C137262",  900, 375, 90),  # 4.7k 1206 (SCL pull-up)
]

print("=== Placing COMM_AND_I2C components ===")
for args in placements:
    place(*args)

print("=== Saving COMM_AND_I2C ===")
rc, txt = run(["sch", "save", "--doc", DOC_COMM])
print("SAVE:", "OK" if '"saved": true' in txt or '"saved":true' in txt else txt[:200])
