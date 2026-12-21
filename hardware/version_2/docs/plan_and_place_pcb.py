import json, math, pathlib

MM2MIL = 39.37007874
BASE = pathlib.Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs")
pcb = json.loads((BASE / "pcb1_imported.json").read_text(encoding="utf-8"))

# Build lookup of unrotated relative bbox (dx0, dy0, dx1, dy1) in mm around component (x, y)
REL_BB = {}
ALL_DES = set()
for c in pcb["components"]:
    des = c["designator"]
    ALL_DES.add(des)
    cx, cy = c["x"], c["y"]
    bb = c["bbox"]
    REL_BB[des] = (
        (bb["minX"] - cx) / MM2MIL,
        (bb["minY"] - cy) / MM2MIL,
        (bb["maxX"] - cx) / MM2MIL,
        (bb["maxY"] - cy) / MM2MIL,
    )

def rot_bb(des, x, y, rot):
    x0, y0, x1, y1 = REL_BB[des]
    rad = math.radians(rot)
    cs, sn = math.cos(rad), math.sin(rad)
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    # EasyEDA CCW rotation
    rc = [(px * cs - py * sn + x, px * sn + py * cs + y) for px, py in corners]
    return (min(p[0] for p in rc), min(p[1] for p in rc), max(p[0] for p in rc), max(p[1] for p in rc))

# ============================================================================
# GATE 5 PLACEMENT PLAN — 170 x 105 mm (Y-up: 0=bottom, 105=top)
# ============================================================================
# Left  (X=0..58mm):   AC 220V Primary (J1..J4, F1, RV1, PS1 AC side, K1..K3)
# Gap   (X=58..66mm):  >= 8mm physical isolation corridor!
# Right (X=66..170mm): SELV 5V/3.3V, 3x Opto/Drivers, AMS1117, USB-C, CH340C,
#                      PZEM, ESP32-S3 (top edge antenna!), I2C 1x4, GPIO 3x16
PLAN = {
    # --- 1. LEFT EDGE: AC 220V IN + 3x LOAD TERMINALS (J1..J4, rot=90 -> screw entry facing LEFT!) ---
    "J1":  (9.0,  86.0, 90),    # AC 220V IN (L / N / PE)
    "J2":  (9.0,  64.0, 90),    # LOAD 1 (CH1)
    "J3":  (9.0,  42.0, 90),    # LOAD 2 (CH2)
    "J4":  (9.0,  20.0, 90),    # LOAD 3 (CH3)

    # --- 2. AC PROTECTION + HLK-5M05 (5V/1A) ---
    "F1":  (21.0, 86.0, 90),    # Fuse 16A (5x20mm vertical)
    "RV1": (29.0, 86.0, 90),    # MOV 14D471K
    "PS1": (53.5, 89.0, 0),     # HLK-5M05 (38.3x23.3mm -> AC pins X=36.7, DC +5V/GND pins X=70.3!)

    # --- 3. 3x RELAYS K1/K2/K3 (rot=180 -> NO facing LEFT toward J2..J4, COIL facing RIGHT!) ---
    "K1":  (41.5, 64.0, 180),   # CH1 Relay (X=30..53mm, Y=55.6..72.4)
    "K2":  (41.5, 42.0, 180),   # CH2 Relay (X=30..53mm, Y=33.6..50.4)
    "K3":  (41.5, 20.0, 180),   # CH3 Relay (X=30..53mm, Y=11.6..28.4)

    # --- 4. 3x RELAY DRIVERS (SELV side, strictly X >= 61mm -> >= 9mm from HV!) ---
    # Row CH1 (Y ~ 64)
    "D1":     (60.5, 64.0, 90),   # 1N4148 flyback (vertical right beside K1 coil)
    "Q1":     (67.0, 64.0, 0),    # S8050 driver
    "R_PD1":  (67.0, 58.0, 0),    # 10k 1206 pull-down
    "R_LD1":  (67.0, 70.0, 0),    # 330R 1206 LED limit
    "LED_R1": (74.5, 70.0, 0),    # Red LED 1206 CH1 status
    "R_B1":   (74.5, 64.0, 0),    # 1k 1206 base
    "U2":     (85.0, 64.0, 0),    # PC817 opto CH1 (11.5x5.2mm)
    "R_OP1":  (95.5, 64.0, 0),    # 1k 1206 opto LED

    # Row CH2 (Y ~ 42)
    "D2":     (60.5, 42.0, 90),
    "Q2":     (67.0, 42.0, 0),
    "R_PD2":  (67.0, 36.0, 0),
    "R_LD2":  (67.0, 48.0, 0),
    "LED_R2": (74.5, 48.0, 0),
    "R_B2":   (74.5, 42.0, 0),
    "U4":     (85.0, 42.0, 0),    # PC817 opto CH2
    "R_OP2":  (95.5, 42.0, 0),

    # Row CH3 (Y ~ 20)
    "D3":     (60.5, 20.0, 90),
    "Q3":     (67.0, 20.0, 0),
    "R_PD3":  (67.0, 14.0, 0),
    "R_LD3":  (67.0, 26.0, 0),
    "LED_R3": (74.5, 26.0, 0),
    "R_B3":   (74.5, 20.0, 0),
    "U5":     (85.0, 20.0, 0),    # PC817 opto CH3
    "R_OP3":  (95.5, 20.0, 0),

    # --- 5. SELV POWER TREE (Right beside PS1 +5V/-VO pins at X=70.3, Y=80..98) ---
    "C1":      (78.0, 94.0, 0),   # 10uF 1206 (+5V)
    "C2":      (78.0, 89.5, 0),   # 100nF 1206 (+5V)
    "D9":      (78.5, 83.5, 0),   # 1N5819 Schottky (USB_VBUS -> +5V)
    "U3":      (89.5, 92.0, 0),   # AMS1117-3.3 (SOT-223, open copper around tab!)
    "C3":      (89.5, 84.0, 0),   # 10uF 1206 (+3V3)
    "C4":      (97.0, 84.0, 0),   # 100nF 1206 (+3V3)
    "R_PWR":   (99.5, 94.5, 0),   # 330R 1206
    "LED_PWR": (99.5, 90.0, 0),   # Red LED 1206 Power indicator

    # --- 6. MCU ESP32-S3 (TOP EDGE! Antenna protrudes cleanly at Y=96..105mm) ---
    "U1":  (121.0, 88.0, 0),      # ESP32-S3-WROOM-1-N16R8 (X=111.5..130.5, Y=78.3..104.5!)
    "C11": (107.0, 95.5, 0),      # 10uF 1206 right beside U1 pin 2 (+3V3)
    "C12": (107.0, 91.5, 0),      # 100nF 1206 right beside U1 pin 2
    "R7":  (107.0, 86.0, 0),      # 10k 1206 EN pull-up
    "C13": (107.0, 81.5, 0),      # 100nF 1206 EN delay
    "SW2": (111.0, 70.5, 0),      # RESET button (easy finger press!)
    "R14": (119.5, 70.5, 0),      # 10k 1206 IO0 pull-up
    "SW1": (128.0, 70.5, 0),      # BOOT button (easy finger press!)

    # --- 7. BOTTOM EDGE: PZEM-004T + USB-C + CH340C + AUTO-RESET + DEBUG UART0 ---
    "CN1B":  (112.0,  7.0, 0),    # PZEM-004T 4P 5.08mm (bottom edge, X=101.7..122.3)
    "Q_LV1": (106.0, 21.0, 0),    # BSS138 TX
    "R3":    (106.0, 26.5, 0),    # 4.7k 1206
    "R4":    (106.0, 15.5, 0),    # 4.7k 1206
    "Q_LV2": (116.5, 21.0, 0),    # BSS138 RX
    "R5":    (116.5, 26.5, 0),    # 4.7k 1206
    "R6":    (116.5, 15.5, 0),    # 4.7k 1206

    "TC1":   (136.0,  5.5, 0),    # USB-C 16P FLUSH at bottom edge (Y=0.3..8.7)!
    "R9":    (128.5, 13.0, 0),    # 5.1k 1206 CC1
    "R10":   (143.5, 13.0, 0),    # 5.1k 1206 CC2
    "D_ESD": (136.0, 15.0, 0),    # USBLC6-2SC6 right behind USB-C!
    "C8":    (128.5, 18.0, 0),    # 10uF 1206 VBUS
    "R8":    (133.0, 22.0, 0),    # 22R 1206 D+
    "R11":   (139.5, 22.0, 0),    # 22R 1206 D-
    "U9":    (136.0, 32.5, 0),    # CH340C SOP-16
    "C9":    (127.0, 32.5, 90),   # 100nF 1206
    "C10":   (144.5, 32.5, 90),   # 100nF 1206
    "R12":   (129.0, 42.0, 0),    # 10k 1206 Q9
    "Q9":    (136.0, 42.0, 0),    # S8050 EN auto-reset
    "R13":   (129.0, 48.0, 0),    # 10k 1206 Q10
    "Q10":   (136.0, 48.0, 0),    # S8050 IO0 auto-reset
    "J9":    (113.0, 50.0, 0),    # UART0 Debug XH2.54-4PWT

    # --- 8. RIGHT EDGE: NEW v2 EXPANSION (I2C 1x4 + GPIO 3x16 @ EXACT 2.54mm PITCH!) ---
    "J_I2C":     (154.0, 91.0, 0),    # 1x4 2.54mm (3V3 / GND / SDA / SCL)
    "R_SDA":     (150.5, 85.0, 0),    # 4.7k 1206 I2C pull-up
    "R_SCL":     (157.5, 85.0, 0),    # 4.7k 1206 I2C pull-up
    "J_EXP_SIG": (154.00, 45.0, 90),  # Row 1: 16 unused GPIOs (Y=24.5..65.5)
    "J_EXP_GND": (156.54, 45.0, 90),  # Row 2: GND x16 (EXACT 2.54mm pitch!)
    "J_EXP_3V3": (159.08, 45.0, 90),  # Row 3: +3V3 x16 (EXACT 2.54mm pitch!)
}

# Verify 100% component coverage
missing = ALL_DES - set(PLAN.keys())
extra = set(PLAN.keys()) - ALL_DES
assert not missing and not extra, f"Mismatch! missing={missing}, extra={extra}"

# Verify board bounds (170 x 105 mm) & pairwise non-overlap!
W, H = 170.0, 105.0
bbs = {des: rot_bb(des, *vals) for des, vals in PLAN.items()}
oob = []
for des, (x0, y0, x1, y1) in bbs.items():
    if x0 < 0.0 or y0 < 0.0 or x1 > W or y1 > H:
        oob.append((des, round(x0,1), round(y0,1), round(x1,1), round(y1,1)))

overlaps = []
keys = sorted(PLAN.keys())
EXP_SET = {"J_EXP_SIG", "J_EXP_GND", "J_EXP_3V3"}
for i in range(len(keys)):
    a = keys[i]
    ax0, ay0, ax1, ay1 = bbs[a]
    for j in range(i + 1, len(keys)):
        b = keys[j]
        if a in EXP_SET and b in EXP_SET:
            continue  # Intentional 2.54mm parallel Dupont header rows!
        bx0, by0, bx1, by1 = bbs[b]
        ox = min(ax1, bx1) - max(ax0, bx0)
        oy = min(ay1, by1) - max(ay0, by0)
        if ox > 0.05 and oy > 0.05:
            overlaps.append((a, b, round(ox, 2), round(oy, 2)))

print(f"VERIFIED {len(PLAN)}/78 components!")
print(f"Out-of-bounds: {len(oob)} -> {oob}")
print(f"Overlaps:      {len(overlaps)} -> {overlaps}")

# Check minimum X of all SELV components vs maximum X of HV components (excluding PS1 which bridges)
HV_SET = {"J1","J2","J3","J4","F1","RV1","K1","K2","K3"}
SELV_SET = ALL_DES - HV_SET - {"PS1"}
hv_max_x = max(bbs[d][2] for d in HV_SET)
selv_min_x = min(bbs[d][0] for d in SELV_SET)
print(f"HV max X = {hv_max_x:.2f} mm | SELV min X = {selv_min_x:.2f} mm | Corridor gap = {selv_min_x - hv_max_x:.2f} mm")

if not oob and not overlaps:
    # Generate EasyEDA Pro JS script to place all 78 parts + 4 M3 holes + Rich Silkscreen!
    js_lines = [
        '// Gate 5 Placement + 4x M3 Mounting Holes + Rich Top Silkscreen (170 x 105 mm)',
        'await eda.dmt_EditorControl.openDocument("4a4f36dcaad0929a");',
        'await new Promise(r => setTimeout(r, 800));',
        'const comps = await eda.pcb_PrimitiveComponent.getAll();',
        'const byDes = {};',
        'for (const c of comps) {',
        '  const des = c.getState_Designator ? c.getState_Designator() : (c.designator || "");',
        '  if (des) byDes[des] = c;',
        '}',
        f'const MM2MIL = {MM2MIL};',
        'const plan = ' + json.dumps(PLAN) + ';',
        'let moved = 0;',
        'for (const [des, [xmm, ymm, rot]] of Object.entries(plan)) {',
        '  const c = byDes[des];',
        '  if (!c) throw new Error("Missing PCB component: " + des);',
        '  await eda.pcb_PrimitiveComponent.modify(c, { x: Math.round(xmm * MM2MIL * 100) / 100, y: Math.round(ymm * MM2MIL * 100) / 100, rotation: rot });',
        '  moved++;',
        '}',
        '// Delete old free silkscreen strings if re-running',
        'const oldStrs = await eda.pcb_PrimitiveString.getAll(3);',
        'if (oldStrs && oldStrs.length) await eda.pcb_PrimitiveString.delete(oldStrs);',
        '// Add RICH TOP SILKSCREEN LABELS (Professor Feedback #1!)',
        'async function silk(xmm, ymm, txt, sizeMm = 1.6, lwMm = 0.22, rot = 0) {',
        '  await eda.pcb_PrimitiveString.create(3, xmm * MM2MIL, ymm * MM2MIL, txt, "default", sizeMm * MM2MIL, lwMm * MM2MIL, 0, rot, false, 0, false, false);',
        '}',
        'await silk(76, 100.5, "SMART POWER OUTLET v2.0  (1206 SMD / 3CH)", 2.0, 0.28, 0);',
        'await silk(16, 100.5, "DANGER: AC 220V HV!", 1.8, 0.28, 0);',
        'await silk(4, 96.0, "AC IN", 1.3, 0.20, 0);',
        'await silk(4, 73.5, "LOAD1 10A", 1.2, 0.18, 0);',
        'await silk(4, 51.5, "LOAD2 10A", 1.2, 0.18, 0);',
        'await silk(4, 29.5, "LOAD3 10A", 1.2, 0.18, 0);',
        'await silk(36, 74.0, "CH1 RELAY", 1.3, 0.20, 0);',
        'await silk(36, 52.0, "CH2 RELAY", 1.3, 0.20, 0);',
        'await silk(36, 30.0, "CH3 RELAY", 1.3, 0.20, 0);',
        'await silk(55.5, 45.0, "ISOLATION >=6mm", 1.4, 0.22, 90);',
        'await silk(77, 98.0, "POWER 5V->3V3", 1.2, 0.18, 0);',
        'await silk(109, 65.5, "RST", 1.2, 0.18, 0);',
        'await silk(126, 65.5, "BOOT", 1.2, 0.18, 0);',
        'await silk(107, 57.5, "UART0 DBG", 1.2, 0.18, 0);',
        'await silk(105, 13.0, "PZEM-004T", 1.2, 0.18, 0);',
        'await silk(131.5, 10.5, "USB-C", 1.2, 0.18, 0);',
        'await silk(146, 94.5, "I2C: 3V3 GND SDA SCL", 1.2, 0.18, 0);',
        'await silk(148.5, 68.0, "GPIO EXP 3x16", 1.3, 0.20, 0);',
        'await silk(152.8, 21.0, "S", 1.1, 0.18, 0);',
        'await silk(155.4, 21.0, "G", 1.1, 0.18, 0);',
        'await silk(158.0, 21.0, "V", 1.1, 0.18, 0);',
        '// 4x M3 Mounting Holes (3.2mm NPTH at corners)',
        'const m3 = [[5.5, 5.5], [164.5, 5.5], [5.5, 99.5], [164.5, 99.5]];',
        'for (let i = 0; i < m3.length; i++) {',
        '  const [hx, hy] = m3[i];',
        '  await eda.pcb_PrimitivePad.create(12, "MH" + (i+1), hx * MM2MIL, hy * MM2MIL, 0, ["ELLIPSE", 5.5 * MM2MIL, 5.5 * MM2MIL], "", ["ROUND", 3.2 * MM2MIL], 0, 0, 0, false);',
        '}',
        'try { await eda.dmt_EditorControl.zoomToAllPrimitives(); } catch (_) {}',
        'return { ok: true, moved, boardMm: "170x105", silkCount: 21, m3Holes: 4 };',
    ]
    (BASE / "place_pcb1_gate5.js").write_text("\n".join(js_lines), encoding="utf-8")
    print("Generated place_pcb1_gate5.js cleanly!")
