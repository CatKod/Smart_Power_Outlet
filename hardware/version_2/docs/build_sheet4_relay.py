import json
import pathlib
import subprocess
import sys

EASYEDA = r"C:\Users\kimvi\.local\bin\easyeda.exe"
DOC_RELAY = "d2bbca3a0eaea884"

raw = pathlib.Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\lcsc_resolved.json").read_text(encoding="utf-8-sig")
data = json.loads(raw[raw.find("{"):])
PARTS = {it["lcsc"]: (it["libraryUuid"], it["uuid"]) for it in data["result"]["components"]}

def run(args):
    p = subprocess.run([EASYEDA] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "").strip()

def place(des, lcsc, x, y, rot=0):
    lib, uuid = PARTS[lcsc]
    args = ["sch", "place", "--doc", DOC_RELAY, "--lib", lib, "--uuid", uuid, "--x", str(x), "--y", str(y), "--designator", des]
    if rot:
        args += ["--rotation", str(rot)]
    rc, txt = run(args)
    ok = '"ok": true' in txt or '"ok":true' in txt
    print(f"PLACE {des:8s} ({lcsc}) @ ({x},{y}) rot={rot} -> {'OK' if ok else 'ERR'}")
    if not ok:
        print("  ", txt[:220])

# 3 identical horizontal rows (matches reference PDF Digital Output.SchDoc!)
# Row 1: CH1 (Y=640), Row 2: CH2 (Y=460), Row 3: CH3 (Y=280)
channels = [
    (1, 640, "U2", "Q1", "K1", "D1", "J2", "R_OP1", "R_B1", "R_PD1", "R_LD1", "LED_R1"),
    (2, 460, "U4", "Q2", "K2", "D2", "J3", "R_OP2", "R_B2", "R_PD2", "R_LD2", "LED_R2"),
    (3, 280, "U5", "Q3", "K3", "D3", "J4", "R_OP3", "R_B3", "R_PD3", "R_LD3", "LED_R3"),
]

print("=== Placing RELAY_3CH components (3 channels) ===")
for ch, y, u_op, q_drv, k_rel, d_fb, j_out, r_op, r_b, r_pd, r_ld, led in channels:
    place(r_op,  "C131398", 140, y,      0)   # 1k 1206 (opto LED limit)
    place(u_op,  "C385058", 270, y,      0)   # CYPC817(C-TP2)
    place(r_b,   "C131398", 410, y,      0)   # 1k 1206 (transistor base)
    place(r_pd,  "C132649", 470, y - 55, 90)  # 10k 1206 (base pull-down -> safe OFF)
    place(q_drv, "C2150",   530, y - 10, 0)   # S8050 NPN driver
    place(r_ld,  "C114944", 630, y + 40, 0)   # 330R 1206 (status LED)
    place(led,   "C125086", 700, y + 40, 0)   # LED Red 1206
    place(d_fb,  "C85057",  660, y - 35, 90)  # 1N4148 flyback
    place(k_rel, "C116963", 810, y,      0)   # G5LE-14 5VDC (10A/250VAC)
    place(j_out, "C557652", 1020, y,     0)   # XY301V-A-5.0-3P LOAD terminal

print("=== Saving RELAY_3CH ===")
rc, txt = run(["sch", "save", "--doc", DOC_RELAY])
print("SAVE:", "OK" if '"saved": true' in txt or '"saved":true' in txt else txt[:200])
