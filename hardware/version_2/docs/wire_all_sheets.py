import json
import pathlib
import subprocess
import sys

EASYEDA = r"C:\Users\kimvi\.local\bin\easyeda.exe"

SHEETS = {
    "POWER_SUPPLY": "bb0f859a2f4ff512",
    "COMM_AND_I2C": "d57a17365c4242e4",
    "RELAY_3CH":    "d2bbca3a0eaea884",
    "MCU_ESP32S3":  "7688e5268dd3ee50",
}

def call_cli(args):
    p = subprocess.run([EASYEDA] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    txt = (p.stdout or "").strip()
    ok = (p.returncode == 0) and ('"ok": true' in txt or '"ok":true' in txt)
    return ok, txt

def connect(doc, pin, net, kind="net_label", direction=None, offset=20):
    args = ["sch", "connect", "--doc", doc, "--pin", pin, "--kind", kind, "--net", net, "--offset", str(offset)]
    if direction:
        args += ["--direction", direction]
    ok, txt = call_cli(args)
    if not ok:
        print(f"  ERR connect {pin} -> {net}: {txt[:180]}")
    return ok

def nc(doc, pin):
    ok, txt = call_cli(["sch", "no-connect", "--doc", doc, "--pin", pin])
    if not ok:
        print(f"  ERR nc {pin}: {txt[:140]}")
    return ok

# Helper to wire a list of (pin, net, kind)
def wire_sheet(name, connections, no_connects=None):
    doc = SHEETS[name]
    print(f"\n=== WIRING {name} ({len(connections)} pins, {len(no_connects or [])} NC) ===")
    ok_c = 0
    for item in connections:
        pin, net, kind = item[0], item[1], item[2]
        direction = item[3] if len(item) > 3 else None
        if connect(doc, pin, net, kind, direction):
            ok_c += 1
    ok_n = 0
    for pin in (no_connects or []):
        if nc(doc, pin):
            ok_n += 1
    ok_s, txt = call_cli(["sch", "save", "--doc", doc])
    print(f"  DONE {name}: {ok_c}/{len(connections)} connected, {ok_n}/{len(no_connects or [])} NC, SAVE={'OK' if ok_s else 'ERR'}")

# ==============================================================================
# SHEET 2: POWER_SUPPLY (AC 220V -> F1 -> MOV -> HLK-5M05 -> +5V -> AMS1117 -> +3V3)
# ==============================================================================
s2_conns = [
    # AC 220V Input Terminal J1 (L, N, PE)
    ("J1:1", "HV_L_IN",    "net_label"),
    ("J1:2", "HV_N",       "net_label"),
    ("J1:3", "PE",         "protective_ground"),
    # Fuse F1 (16A 250V)
    ("F1:1", "HV_L_IN",    "net_label"),
    ("F1:2", "HV_L_FUSED", "net_label"),
    # MOV RV1 (14D471K)
    ("RV1:1", "HV_L_FUSED", "net_label"),
    ("RV1:2", "HV_N",       "net_label"),
    # PS1 HLK-5M05 (1:AC(N), 2:AC(L), 3:-VO, 4:+VO)
    ("PS1:1", "HV_N",       "net_label"),
    ("PS1:2", "HV_L_FUSED", "net_label"),
    ("PS1:3", "GND",        "ground"),
    ("PS1:4", "+5V",        "power"),
    # Diode OR-ing D9 (1N5819: 2:A, 1:C)
    ("D9:2",  "USB_VBUS",   "power"),
    ("D9:1",  "+5V",        "power"),
    # +5V Filter Caps (1206)
    ("C1:1",  "+5V",        "power"),
    ("C1:2",  "GND",        "ground"),
    ("C2:1",  "+5V",        "power"),
    ("C2:2",  "GND",        "ground"),
    # LDO U3 AMS1117-3.3 (1:ADJ/GND, 2:OUT, 3:IN, 4:OUT)
    ("U3:1",  "GND",        "ground"),
    ("U3:3",  "+5V",        "power"),
    ("U3:2",  "+3V3",       "power"),
    ("U3:4",  "+3V3",       "power"),
    # +3V3 Output Filter Caps (1206)
    ("C3:1",  "+3V3",       "power"),
    ("C3:2",  "GND",        "ground"),
    ("C4:1",  "+3V3",       "power"),
    ("C4:2",  "GND",        "ground"),
    # Power Status LED (1206)
    ("R_PWR:1",   "+3V3",    "power"),
    ("R_PWR:2",   "LED_PWR_A", "net_label"),
    ("LED_PWR:2", "LED_PWR_A", "net_label"),
    ("LED_PWR:1", "GND",       "ground"),
]

# ==============================================================================
# SHEET 3: COMM_AND_I2C (USB-C + ESD + CH340C + Auto-Reset + Debug + PZEM + I2C)
# ==============================================================================
s3_conns = [
    # USB-C TC1
    ("TC1:A1",  "GND",      "ground"),
    ("TC1:B1",  "GND",      "ground"),
    ("TC1:A12", "GND",      "ground"),
    ("TC1:B12", "GND",      "ground"),
    ("TC1:0",   "GND",      "ground"),
    ("TC1:1",   "GND",      "ground"),
    ("TC1:2",   "GND",      "ground"),
    ("TC1:3",   "GND",      "ground"),
    ("TC1:A4",  "USB_VBUS", "power"),
    ("TC1:B4",  "USB_VBUS", "power"),
    ("TC1:A9",  "USB_VBUS", "power"),
    ("TC1:B9",  "USB_VBUS", "power"),
    ("TC1:A5",  "USB_CC1",  "net_label"),
    ("TC1:B5",  "USB_CC2",  "net_label"),
    ("TC1:A6",  "USB_DP",   "net_label"),
    ("TC1:B6",  "USB_DP",   "net_label"),
    ("TC1:A7",  "USB_DN",   "net_label"),
    ("TC1:B7",  "USB_DN",   "net_label"),
    # CC pull-down 5.1k (1206)
    ("R9:1",  "USB_CC1", "net_label"),
    ("R9:2",  "GND",     "ground"),
    ("R10:1", "USB_CC2", "net_label"),
    ("R10:2", "GND",     "ground"),
    # VBUS Cap 10uF (1206)
    ("C8:1",  "USB_VBUS", "power"),
    ("C8:2",  "GND",      "ground"),
    # ESD USBLC6-2SC6
    ("D_ESD:1", "USB_DP",   "net_label"),
    ("D_ESD:2", "GND",      "ground"),
    ("D_ESD:3", "USB_DN",   "net_label"),
    ("D_ESD:4", "USB_DN",   "net_label"),
    ("D_ESD:5", "USB_VBUS", "power"),
    ("D_ESD:6", "USB_DP",   "net_label"),
    # Series 22R (1206)
    ("R8:1",  "USB_DP",   "net_label"),
    ("R8:2",  "CH340_DP", "net_label"),
    ("R11:1", "USB_DN",   "net_label"),
    ("R11:2", "CH340_DN", "net_label"),
    # CH340C U9
    ("U9:1",  "GND",      "ground"),
    ("U9:2",  "UART0_RX", "net_label"),   # CH340 TXD -> ESP RXD0
    ("U9:3",  "UART0_TX", "net_label"),   # CH340 RXD <- ESP TXD0
    ("U9:4",  "+3V3",     "power"),       # V3 tied to +3V3 for 3.3V IO
    ("U9:5",  "CH340_DP", "net_label"),
    ("U9:6",  "CH340_DN", "net_label"),
    ("U9:13", "USB_DTR",  "net_label"),
    ("U9:14", "USB_RTS",  "net_label"),
    ("U9:16", "+3V3",     "power"),
    # CH340C bypass caps (1206)
    ("C9:1",  "+3V3", "power"),
    ("C9:2",  "GND",  "ground"),
    ("C10:1", "+3V3", "power"),
    ("C10:2", "GND",  "ground"),
    # Auto-reset 2x S8050 (Q9 -> EN, Q10 -> IO0)
    ("R12:1", "USB_RTS",  "net_label"),
    ("R12:2", "Q9_B",     "net_label"),
    ("Q9:1",  "Q9_B",     "net_label"),
    ("Q9:2",  "USB_DTR",  "net_label"),
    ("Q9:3",  "ESP_EN",   "net_label"),
    ("R13:1", "USB_DTR",  "net_label"),
    ("R13:2", "Q10_B",    "net_label"),
    ("Q10:1", "Q10_B",    "net_label"),
    ("Q10:2", "USB_RTS",  "net_label"),
    ("Q10:3", "ESP_IO0",  "net_label"),
    # Debug UART0 Header J9
    ("J9:1", "+3V3",     "power"),
    ("J9:2", "UART0_TX", "net_label"),
    ("J9:3", "UART0_RX", "net_label"),
    ("J9:4", "GND",      "ground"),
    ("J9:5", "GND",      "ground"),
    ("J9:6", "GND",      "ground"),
    # PZEM-004T 4P CN1B + BSS138 Level Shifter (5V <-> 3.3V)
    ("CN1B:1", "+5V",     "power"),
    ("CN1B:2", "GND",     "ground"),
    ("CN1B:3", "PZEM_TX", "net_label"),
    ("CN1B:4", "PZEM_RX", "net_label"),
    # Q_LV1: PZEM_UART_TX (3V3) <-> PZEM_RX (5V)
    ("Q_LV1:1", "+3V3",         "power"),
    ("Q_LV1:2", "PZEM_UART_TX", "net_label"),
    ("Q_LV1:3", "PZEM_RX",      "net_label"),
    ("R3:1", "+3V3",         "power"),
    ("R3:2", "PZEM_UART_TX", "net_label"),
    ("R4:1", "+5V",          "power"),
    ("R4:2", "PZEM_RX",      "net_label"),
    # Q_LV2: PZEM_UART_RX (3V3) <-> PZEM_TX (5V)
    ("Q_LV2:1", "+3V3",         "power"),
    ("Q_LV2:2", "PZEM_UART_RX", "net_label"),
    ("Q_LV2:3", "PZEM_TX",      "net_label"),
    ("R5:1", "+3V3",         "power"),
    ("R5:2", "PZEM_UART_RX", "net_label"),
    ("R6:1", "+5V",          "power"),
    ("R6:2", "PZEM_TX",      "net_label"),
    # NEW v2: I2C 1x4 Expansion Header + 4.7k pull-up (1206)
    ("J_I2C:1", "+3V3",    "power"),
    ("J_I2C:2", "GND",     "ground"),
    ("J_I2C:3", "I2C_SDA", "net_label"),
    ("J_I2C:4", "I2C_SCL", "net_label"),
    ("R_SDA:1", "+3V3",    "power"),
    ("R_SDA:2", "I2C_SDA", "net_label"),
    ("R_SCL:1", "+3V3",    "power"),
    ("R_SCL:2", "I2C_SCL", "net_label"),
]
s3_nc = ["TC1:A8", "TC1:B8", "U9:7", "U9:8", "U9:9", "U9:10", "U9:11", "U9:12", "U9:15"]

# ==============================================================================
# SHEET 4: RELAY_3CH (3x Isolated G5LE-14 5VDC + PC817 + S8050 + Flyback + LED)
# ==============================================================================
s4_conns = []
s4_nc = []
ch_defs = [
    (1, "RELAY1_CTRL", "U2", "Q1", "K1", "D1", "J2", "R_OP1", "R_B1", "R_PD1", "R_LD1", "LED_R1"),
    (2, "RELAY2_CTRL", "U4", "Q2", "K2", "D2", "J3", "R_OP2", "R_B2", "R_PD2", "R_LD2", "LED_R2"),
    (3, "RELAY3_CTRL", "U5", "Q3", "K3", "D3", "J4", "R_OP3", "R_B3", "R_PD3", "R_LD3", "LED_R3"),
]
for ch, ctrl, u_op, q, k, d_fb, j_out, r_op, r_b, r_pd, r_ld, led in ch_defs:
    op_an   = f"OP{ch}_AN"
    op_em   = f"OP{ch}_EM"
    q_b     = f"RLY{ch}_B"
    coil_n  = f"RLY{ch}_COIL_N"
    led_a   = f"LED_R{ch}_A"
    hv_out  = f"HV_L_OUT{ch}"
    s4_conns += [
        # Opto LED input
        (f"{r_op}:1", ctrl,  "net_label"),
        (f"{r_op}:2", op_an, "net_label"),
        (f"{u_op}:1", op_an, "net_label"),
        (f"{u_op}:2", "GND", "ground"),
        # Opto transistor -> S8050 base (with 10k pull-down for safe OFF at reset)
        (f"{u_op}:4", "+5V", "power"),
        (f"{u_op}:3", op_em, "net_label"),
        (f"{r_b}:1",  op_em, "net_label"),
        (f"{r_b}:2",  q_b,   "net_label"),
        (f"{r_pd}:1", q_b,   "net_label"),
        (f"{r_pd}:2", "GND", "ground"),
        # S8050 driver
        (f"{q}:1", q_b,    "net_label"),
        (f"{q}:2", "GND",  "ground"),
        (f"{q}:3", coil_n, "net_label"),
        # Relay coil + flyback diode
        (f"{k}:5",    "+5V",  "power"),
        (f"{k}:2",    coil_n, "net_label"),
        (f"{d_fb}:1", "+5V",  "power"),
        (f"{d_fb}:2", coil_n, "net_label"),
        # Relay channel status LED (1206)
        (f"{r_ld}:1", "+5V",  "power"),
        (f"{r_ld}:2", led_a,  "net_label"),
        (f"{led}:2",  led_a,  "net_label"),
        (f"{led}:1",  coil_n, "net_label"),
        # Relay AC 220V contacts -> Load terminal
        (f"{k}:1",     "HV_L_FUSED", "net_label"),
        (f"{k}:3",     hv_out,       "net_label"),
        (f"{j_out}:1", hv_out,       "net_label"),
        (f"{j_out}:2", "HV_N",       "net_label"),
        (f"{j_out}:3", "PE",         "protective_ground"),
    ]
    s4_nc.append(f"{k}:4")  # NC contact intentionally unconnected

# ==============================================================================
# SHEET 5: MCU_ESP32S3 (ESP32-S3-WROOM-1 + Buttons + 3-Row GPIO Exp 3x16)
# ==============================================================================
exp_gpios = [
    (1,  "GPIO1",  "39"),
    (2,  "GPIO2",  "38"),
    (3,  "GPIO7",  "7"),
    (4,  "GPIO10", "18"),
    (5,  "GPIO11", "19"),
    (6,  "GPIO12", "20"),
    (7,  "GPIO13", "21"),
    (8,  "GPIO14", "22"),
    (9,  "GPIO15", "8"),
    (10, "GPIO16", "9"),
    (11, "GPIO21", "23"),
    (12, "GPIO38", "31"),
    (13, "GPIO39", "32"),
    (14, "GPIO40", "33"),
    (15, "GPIO41", "34"),
    (16, "GPIO42", "35"),
]

s5_conns = [
    # Power & GND
    ("U1:1",  "GND",  "ground"),
    ("U1:2",  "+3V3", "power"),
    ("U1:40", "GND",  "ground"),
    ("U1:41", "GND",  "ground"),
    # Bypass caps (1206)
    ("C11:1", "+3V3", "power"),
    ("C11:2", "GND",  "ground"),
    ("C12:1", "+3V3", "power"),
    ("C12:2", "GND",  "ground"),
    # EN / RESET (SW2)
    ("U1:3",  "ESP_EN", "net_label"),
    ("R7:1",  "+3V3",   "power"),
    ("R7:2",  "ESP_EN", "net_label"),
    ("C13:1", "ESP_EN", "net_label"),
    ("C13:2", "GND",    "ground"),
    ("SW2:1", "ESP_EN", "net_label"),
    ("SW2:2", "GND",    "ground"),
    # IO0 / BOOT (SW1)
    ("U1:27", "ESP_IO0", "net_label"),
    ("R14:1", "+3V3",    "power"),
    ("R14:2", "ESP_IO0", "net_label"),
    ("SW1:1", "ESP_IO0", "net_label"),
    ("SW1:2", "GND",     "ground"),
    # Fixed Peripherals
    ("U1:4",  "RELAY1_CTRL",  "net_label"),
    ("U1:5",  "RELAY2_CTRL",  "net_label"),
    ("U1:6",  "RELAY3_CTRL",  "net_label"),
    ("U1:10", "PZEM_UART_TX", "net_label"),
    ("U1:11", "PZEM_UART_RX", "net_label"),
    ("U1:12", "I2C_SDA",      "net_label"),
    ("U1:17", "I2C_SCL",      "net_label"),
    ("U1:36", "UART0_RX",     "net_label"),
    ("U1:37", "UART0_TX",     "net_label"),
]

# 3-Row GPIO Expansion Header (3x16)
for idx, gname, u1_pin in exp_gpios:
    s5_conns.append((f"U1:{u1_pin}",     gname,  "net_label"))
    s5_conns.append((f"J_EXP_SIG:{idx}", gname,  "net_label"))
    s5_conns.append((f"J_EXP_GND:{idx}", "GND",  "ground"))
    s5_conns.append((f"J_EXP_3V3:{idx}", "+3V3", "power"))

# Reserved / Strapping pins intentionally left NC (safe!)
s5_nc = ["U1:13", "U1:14", "U1:15", "U1:16", "U1:24", "U1:25", "U1:26", "U1:28", "U1:29", "U1:30"]

# Run all 4 sheets!
which = sys.argv[1:] if len(sys.argv) > 1 else ["POWER_SUPPLY", "COMM_AND_I2C", "RELAY_3CH", "MCU_ESP32S3"]
plan = {
    "POWER_SUPPLY": (s2_conns, []),
    "COMM_AND_I2C": (s3_conns, s3_nc),
    "RELAY_3CH":    (s4_conns, s4_nc),
    "MCU_ESP32S3":  (s5_conns, s5_nc),
}
for name in which:
    c, n = plan[name]
    wire_sheet(name, c, n)
