import json, math
from pathlib import Path
import numpy as np

from kipi.sources.easyeda_pro.source import EasyedaProSource
from kipi.dc.pi.model import PISetup, Vrm, Load, DcLink, PinRef
from kipi.dc.solver.setup import SolveSettings
from kipi.dc.thermal.model import ThermalSettings
from kipi.dc.thermal.cosim import solve_electrothermal
from kipi.dc.report.html import write_report

EPRO2 = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\fab\SmartOutlet_v2_VN_DIY_final.epro2')
OUT_DIR = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\kipi')
OUT_DIR.mkdir(parents=True, exist_ok=True)

snap = EasyedaProSource(EPRO2).load()
orig_cu = [(c.name, round(c.thickness_mm, 5)) for c in snap.stackup.copper]
print("Native .epro2 copper stackup:", orig_cu)
assert all(abs(c.thickness_mm - 0.070) < 0.002 for c in snap.stackup.copper), f"Expected 2oz (0.070mm), got {orig_cu}"

def summarize_tree(label, tree):
    res = {"label": label, "solve_s": round(tree.solve_s, 2), "warnings": list(tree.warnings), "loads": [], "thermal": {}}
    for l in tree.loads:
        res["loads"].append({
            "name": l.name, "current_a": round(l.current, 4),
            "v_effective": round(l.v_effective, 5),
            "drop_mv": round(l.drop * 1000.0, 3),
            "drop_pct": round(l.drop_pct, 3),
            "verdict": l.verdict,
        })
    if tree.thermal:
        th = tree.thermal
        hx, hy, tmax = th.hottest()
        res["thermal"] = {
            "ambient_c": th.settings.ambient_c,
            "t_max_c": round(tmax, 2),
            "dt_rise_c": round(tmax - th.settings.ambient_c, 2),
            "hottest_xy_mm": [round(hx, 2), round(hy, 2)],
            "heat_total_w": round(th.heat_w, 4),
        }
    return res

# 1. SELV Power Tree + Coupled Electro-Thermal (2oz native, 25C & 45C)
def build_selv(ambient_c=25.0):
    vrms = [
        Vrm(name="PS1_5V", output=PinRef("PS1", "+5V", ["4"]), ground=PinRef("PS1", "GND", ["3"]),
            voltage=5.0, kind="source", current_limit_a=1.0, bandwidth_khz=50.0),
        Vrm(name="U3_3V3", output=PinRef("U3", "+3V3", ["2", "4"]), input=PinRef("U3", "+5V", ["3"]),
            ground=PinRef("U3", "GND", ["1"]), voltage=3.3, kind="ldo", dropout_v=1.1,
            quiescent_a=0.005, current_limit_a=0.8, bandwidth_khz=100.0),
    ]
    loads = [
        # Q1/Q2/Q3 are S8050 TO-92 -> Emitter (GND) is pin 1!
        Load(name="K1_Coil", supply=PinRef("K1", "+5V", ["5"]), ground=PinRef("Q1", "GND", ["1"]), current=0.076, tol_min=-10.0, tol_max=10.0),
        Load(name="K2_Coil", supply=PinRef("K2", "+5V", ["5"]), ground=PinRef("Q2", "GND", ["1"]), current=0.076, tol_min=-10.0, tol_max=10.0),
        Load(name="K3_Coil", supply=PinRef("K3", "+5V", ["5"]), ground=PinRef("Q3", "GND", ["1"]), current=0.076, tol_min=-10.0, tol_max=10.0),
        Load(name="CN1B_PZEM", supply=PinRef("CN1B", "+5V", ["1"]), ground=PinRef("CN1B", "GND", ["2"]), current=0.025, tol_min=-5.0, tol_max=5.0),
        Load(name="U1_ESP32S3", supply=PinRef("U1", "+3V3", ["2"]), ground=PinRef("U1", "GND", ["1", "40", "41"]), current=0.250, tol_min=-9.0, tol_max=9.0),
        Load(name="U9_CH340C", supply=PinRef("U9", "+3V3", ["16", "4"]), ground=PinRef("U9", "GND", ["1"]), current=0.015, tol_min=-5.0, tol_max=5.0),
        Load(name="J_I2C_Ext", supply=PinRef("J_I2C", "+3V3", ["1"]), ground=PinRef("J_I2C", "GND", ["2"]), current=0.020, tol_min=-5.0, tol_max=5.0),
        Load(name="J_EXP_Ext", supply=PinRef("J_EXP_3V3", "+3V3", ["1"]), ground=PinRef("J_EXP_GND", "GND", ["1"]), current=0.030, tol_min=-5.0, tol_max=5.0),
    ]
    thermal = ThermalSettings(enabled=True, ambient_c=ambient_c, iterations=4, airflow_m_s=0.0, grid_mm=1.2, component_heat=True, max_temp_c=85.0, max_rise_c=40.0)
    return PISetup(vrms=vrms, loads=loads, links=[], settings=SolveSettings(max_edge_mm=1.0), via_current_limit_a=0.5, thermal=thermal)

print("\n=== SIM 1: SELV 2oz 25C ===")
s25 = build_selv(25.0)
t25 = solve_electrothermal(snap, s25, s25.thermal)
res25 = summarize_tree("SELV_VN_DIY_2oz_25C", t25)
print(json.dumps(res25, indent=2))
try:
    write_report(OUT_DIR / "kipi_vn_diy_selv_report.html", t25, {}, snap, s25)
except Exception as e:
    print("Note write_report SELV:", e)

print("\n=== SIM 2: AC 220V 10A Worst-Case K3 (J4) @ Native 2oz ===")
vrms_hv = [Vrm(name="AC_MAINS_J1", output=PinRef("J1", "$2N38", ["1"]), ground=PinRef("J1", "HV_N", ["2"]), voltage=220.0, kind="source", current_limit_a=16.0)]
links_hv = [
    DcLink(name="F1_Fuse10A", side_a=PinRef("F1", "$2N38", ["1"]), side_b=PinRef("F1", "HV_L_FUSED", ["2"]), resistance=0.010),
    DcLink(name="K1_Contact", side_a=PinRef("K1", "HV_L_FUSED", ["1"]), side_b=PinRef("K1", "$4N277", ["3"]), resistance=0.030),
    DcLink(name="K2_Contact", side_a=PinRef("K2", "HV_L_FUSED", ["1"]), side_b=PinRef("K2", "$4N290", ["3"]), resistance=0.030),
    DcLink(name="K3_Contact", side_a=PinRef("K3", "HV_L_FUSED", ["1"]), side_b=PinRef("K3", "$4N303", ["3"]), resistance=0.030),
]
loads_hv = [Load(name="J4_CH3_Load", supply=PinRef("J4", "$4N303", ["1"]), ground=PinRef("J4", "HV_N", ["2"]), current=10.0)]
th_hv = ThermalSettings(enabled=True, ambient_c=25.0, iterations=4, airflow_m_s=0.0, grid_mm=1.2, component_heat=False, max_temp_c=85.0, max_rise_c=35.0)
s_hv = PISetup(vrms=vrms_hv, loads=loads_hv, links=links_hv, settings=SolveSettings(max_edge_mm=1.0), via_current_limit_a=1.0, thermal=th_hv)
t_hv = solve_electrothermal(snap, s_hv, s_hv.thermal)
res_hv = summarize_tree("HV_VN_DIY_10A_K3_2oz", t_hv)
print(json.dumps(res_hv, indent=2))
try:
    write_report(OUT_DIR / "kipi_vn_diy_hv_10a_report.html", t_hv, {}, snap, s_hv)
except Exception as e:
    print("Note write_report HV:", e)

# Also run HV↔SELV & L↔N minimum clearance audit directly from KiPI snap!
hv_nets = {'$2N38','HV_L_FUSED','$4N277','$4N290','$4N303','HV_N','PE'}
hv_pts = []
selv_pts = []
for fp in snap.footprints:
    ref = getattr(fp, 'reference', '')
    for p in getattr(fp, 'pads', []):
        net = getattr(p, 'net', '')
        x = getattr(p, 'x_mm', getattr(p, 'x', None))
        y = getattr(p, 'y_mm', getattr(p, 'y', None))
        if x is None or y is None or not net:
            continue
        if net in hv_nets:
            hv_pts.append((ref, net, float(x), float(y)))
        else:
            selv_pts.append((ref, net, float(x), float(y)))

min_hv_selv = (999.0, None, None)
for a in hv_pts:
    for b in selv_pts:
        # Exclude K1/K2/K3 internal coil-to-contact spacing (fixed by Omron G5LE-14 datasheet 4kV!)
        if a[0] == b[0] and a[0] in ('K1','K2','K3','PS1'):
            continue
        dist = math.hypot(a[2]-b[2], a[3]-b[3])
        if dist < min_hv_selv[0]:
            min_hv_selv = (dist, a, b)

min_ln = (999.0, None, None)
l_nets = {'$2N38','HV_L_FUSED','$4N277','$4N290','$4N303'}
for a in hv_pts:
    if a[1] not in l_nets: continue
    for b in hv_pts:
        if b[1] != 'HV_N': continue
        dist = math.hypot(a[2]-b[2], a[3]-b[3])
        if dist < min_ln[0]:
            min_ln = (dist, a, b)

audit = {
    "native_copper_mm": orig_cu,
    "min_hv_selv_pad_center_mm": round(min_hv_selv[0], 2),
    "min_hv_selv_pair": [min_hv_selv[1], min_hv_selv[2]],
    "min_l_to_n_pad_center_mm": round(min_ln[0], 2),
    "min_l_to_n_pair": [min_ln[1], min_ln[2]],
    "selv_2oz_25c": res25,
    "hv_10a_k3_2oz": res_hv
}
(OUT_DIR / "vn_diy_kipi_results.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
print("\n=== CREEPAGE SUMMARY ===")
print("Min HV<->SELV (excl. internal K1..3/PS1):", round(min_hv_selv[0], 2), "mm", min_hv_selv[1], "<->", min_hv_selv[2])
print("Min L<->N pad center:", round(min_ln[0], 2), "mm", min_ln[1], "<->", min_ln[2])
print("SAVED -> kipi/vn_diy_kipi_results.json")
