import json, math, os, sys
from pathlib import Path
import numpy as np

from kipi.sources.easyeda_pro.source import EasyedaProSource
from kipi.dc.pi.model import PISetup, Vrm, Load, DcLink, PinRef
from kipi.dc.solver.setup import SolveSettings
from kipi.dc.thermal.model import ThermalSettings
from kipi.dc.thermal.cosim import solve_electrothermal
from kipi.ac.model import ACSettings, CapModel, Probe
from kipi.ac.solver.sweep import solve_ac
from kipi.dc.report.html import write_report
from kipi.ac.html_report import write_ac_report
from kipi.core.progress import ProgressReporter

EPRO2 = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\source\SmartOutlet_v2_gate6.epro2')
OUT_DIR = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi')
OUT_DIR.mkdir(parents=True, exist_ok=True)

def load_snap(copper_mm=0.070):
    snap = EasyedaProSource(EPRO2).load()
    orig_cu = [(c.name, round(c.thickness_mm, 5)) for c in snap.stackup.copper]
    for c in snap.stackup.copper:
        c.thickness_mm = copper_mm
    snap.stackup.edited = True
    return snap, orig_cu

def print_fp_values(snap):
    caps = {}
    for fp in snap.footprints:
        ref = getattr(fp, 'reference', getattr(fp, 'name', ''))
        if ref.startswith('C') and not ref.startswith('CN'):
            caps[ref] = getattr(fp, 'value', '')
    print("Capacitor values in epro2:", sorted(caps.items()))

snap_2oz, orig_cu = load_snap(0.070)
print("Original epro2 copper stackup:", orig_cu, "-> overridden to 2oz (0.070 mm)")
print_fp_values(snap_2oz)

# =====================================================================
# 1. SELV POWER TREE + COUPLED ELECTRO-THERMAL (2oz, 25C & 45C)
# =====================================================================
def build_selv_setup(ambient_c=25.0):
    vrms = [
        Vrm(
            name="PS1_5V",
            output=PinRef("PS1", "+5V", ["4"]),
            ground=PinRef("PS1", "GND", ["3"]),
            voltage=5.0,
            kind="source",
            current_limit_a=1.0,
            bandwidth_khz=50.0,
        ),
        Vrm(
            name="U3_3V3",
            output=PinRef("U3", "+3V3", ["2", "4"]),
            input=PinRef("U3", "+5V", ["3"]),
            ground=PinRef("U3", "GND", ["1"]),
            voltage=3.3,
            kind="ldo",
            dropout_v=1.1,
            quiescent_a=0.005,
            current_limit_a=0.8,
            bandwidth_khz=100.0,
        ),
    ]
    loads = [
        # 3 Relay coils ON simultaneously (76 mA each, per Gate 4 SPICE!)
        Load(name="K1_Coil", supply=PinRef("K1", "+5V", ["5"]), ground=PinRef("Q1", "GND", ["2"]), current=0.076, tol_min=-10.0, tol_max=10.0),
        Load(name="K2_Coil", supply=PinRef("K2", "+5V", ["5"]), ground=PinRef("Q2", "GND", ["2"]), current=0.076, tol_min=-10.0, tol_max=10.0),
        Load(name="K3_Coil", supply=PinRef("K3", "+5V", ["5"]), ground=PinRef("Q3", "GND", ["2"]), current=0.076, tol_min=-10.0, tol_max=10.0),
        # PZEM-004T 5V UART interface
        Load(name="CN1B_PZEM", supply=PinRef("CN1B", "+5V", ["1"]), ground=PinRef("CN1B", "GND", ["2"]), current=0.025, tol_min=-5.0, tol_max=5.0),
        # ESP32-S3 WiFi TX continuous peak (250 mA @ 3.3V)
        Load(name="U1_ESP32S3", supply=PinRef("U1", "+3V3", ["2"]), ground=PinRef("U1", "GND", ["1", "40", "41"]), current=0.250, tol_min=-9.0, tol_max=9.0),
        # CH340C USB-UART
        Load(name="U9_CH340C", supply=PinRef("U9", "+3V3", ["16", "4"]), ground=PinRef("U9", "GND", ["1"]), current=0.015, tol_min=-5.0, tol_max=5.0),
        # External I2C & GPIO expansion headers
        Load(name="J_I2C_Ext", supply=PinRef("J_I2C", "+3V3", ["1"]), ground=PinRef("J_I2C", "GND", ["2"]), current=0.020, tol_min=-5.0, tol_max=5.0),
        Load(name="J_EXP_Ext", supply=PinRef("J_EXP_3V3", "+3V3", ["1"]), ground=PinRef("J_EXP_GND", "GND", ["1"]), current=0.030, tol_min=-5.0, tol_max=5.0),
    ]
    # Real 1206 MLCC capacitor models (with ESR, ESL, DC bias rating, dielectric)
    caps = [
        CapModel(name="100nF_1206_X7R_50V", capacitance_f=100e-9, esl_h=1.0e-9, esr_ohm=0.035,
                 refs=["C1", "C3", "C9", "C12"], rated_v=50.0, kept_at_rated_pct=65.0, dielectric="X7R", mfg_tolerance_pct=10.0),
        CapModel(name="10uF_1206_X5R_25V", capacitance_f=10e-6, esl_h=1.2e-9, esr_ohm=0.015,
                 refs=["C2", "C4", "C10", "C11"], rated_v=25.0, kept_at_rated_pct=45.0, dielectric="X5R", mfg_tolerance_pct=10.0),
    ]
    probes = [
        Probe(name="U1_ESP32S3_3V3", rail=PinRef("U1", "+3V3", ["2"]), ground=PinRef("U1", "GND", ["1", "40", "41"]),
              target_ohm=0.60, target_hz=50e6, step_a=0.25, slew_a_per_us=0.5),
        Probe(name="U9_CH340C_3V3", rail=PinRef("U9", "+3V3", ["16", "4"]), ground=PinRef("U9", "GND", ["1"]),
              target_ohm=1.50, target_hz=20e6, step_a=0.05, slew_a_per_us=0.2),
        Probe(name="U3_Input_5V", rail=PinRef("U3", "+5V", ["3"]), ground=PinRef("U3", "GND", ["1"]),
              target_ohm=0.50, target_hz=20e6, step_a=0.25, slew_a_per_us=0.1),
        Probe(name="K1_Coil_5V", rail=PinRef("K1", "+5V", ["5"]), ground=PinRef("Q1", "GND", ["2"]),
              target_ohm=1.50, target_hz=10e6, step_a=0.08, slew_a_per_us=0.05),
    ]
    thermal = ThermalSettings(enabled=True, ambient_c=ambient_c, iterations=4, airflow_m_s=0.0, grid_mm=1.2, component_heat=True, max_temp_c=85.0, max_rise_c=40.0)
    ac = ACSettings(f_start_hz=1e3, f_stop_hz=100e6, points_per_decade=30, field_points_per_decade=6,
                    max_edge_mm=2.5, dc_bias=True, mfg_tolerance=True, aging=False, temperature="thermal")
    settings = SolveSettings(max_edge_mm=1.0)
    return PISetup(vrms=vrms, loads=loads, links=[], settings=settings, via_current_limit_a=0.5, thermal=thermal, caps=caps, probes=probes, ac=ac)

print("\n=== RUNNING SIM 1A: SELV Power Tree + Coupled Electro-Thermal (2oz, 25C ambient) ===")
setup_25 = build_selv_setup(25.0)
try:
    if hasattr(setup_25, 'save'):
        setup_25.save(OUT_DIR / "smartoutlet_v2_selv_setup.yaml")
except Exception as e:
    print("Note save_setup:", e)

tree_25 = solve_electrothermal(snap_2oz, setup_25, setup_25.thermal)
print(f"SELV 25C solve time: {tree_25.solve_s:.2f}s | warnings: {tree_25.warnings}")

def summarize_tree(label, tree, setup):
    res = {"label": label, "solve_s": round(tree.solve_s, 2), "warnings": list(tree.warnings), "vrms": [], "loads": [], "groups": [], "thermal": {}}
    for v in tree.vrms:
        res["vrms"].append({
            "name": v.name, "v_out": round(v.v_out, 5) if v.v_out is not None else None,
            "i_out_a": round(v.i_out, 4) if v.i_out is not None else None,
            "v_in": round(v.v_in, 5) if v.v_in is not None else None,
            "p_loss_w": round(v.p_loss, 4) if v.p_loss is not None else None,
            "passed": v.passed,
        })
    for l in tree.loads:
        res["loads"].append({
            "name": l.name, "current_a": round(l.current, 4),
            "nominal_v": round(l.nominal, 4),
            "v_supply": round(l.v_supply, 5),
            "v_ground": round(l.v_ground, 5) if l.v_ground is not None else 0.0,
            "v_effective": round(l.v_effective, 5),
            "drop_mv": round(l.drop * 1000.0, 3),
            "drop_pct": round(l.drop_pct, 3),
            "verdict": l.verdict,
        })
    for gname, g in tree.groups.items():
        f = g.result.fields
        nv = g.result.solution.node_v
        v_fin = nv[np.isfinite(nv)]
        max_via_i = max((abs(v.current) for v in f.vias), default=0.0)
        max_j = float(np.nanmax(f.j_density)) if len(f.j_density) else 0.0
        p_cu = float(np.nansum(f.tri_power)) if len(f.tri_power) else 0.0
        p_via = sum(v.power for v in f.vias)
        series_out = [{"name": s.name, "i_a": round(s.current, 4), "dv_mv": round(abs(s.v_a - s.v_b)*1000.0, 2), "p_mw": round(s.power*1000.0, 2)} for s in f.series]
        res["groups"].append({
            "net": gname,
            "v_min": round(float(np.min(v_fin)), 5) if len(v_fin) else None,
            "v_max": round(float(np.max(v_fin)), 5) if len(v_fin) else None,
            "span_mv": round((float(np.max(v_fin)) - float(np.min(v_fin))) * 1000.0, 3) if len(v_fin) else None,
            "max_j_a_mm2": round(max_j, 3), "max_via_a": round(max_via_i, 4), "via_count": len(f.vias),
            "p_copper_mw": round(p_cu * 1000.0, 3), "p_via_mw": round(p_via * 1000.0, 3),
            "series": series_out,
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
            "heat_by_kind_w": {k: round(v, 4) for k, v in th.heat_by_kind.items()},
            "vrm_loss_w": round(th.vrm_loss_w, 4),
            "link_loss_w": round(th.link_loss_w, 4),
            "history": th.history,
        }
    return res

sum_selv_25 = summarize_tree("SELV_2oz_25C", tree_25, setup_25)
print(json.dumps(sum_selv_25, indent=2))

# Write official KiPI HTML Report for SELV 25C
try:
    write_report(OUT_DIR / "kipi_selv_dc_thermal_report.html", tree_25, {}, snap_2oz, setup_25)
    print("Wrote kipi_selv_dc_thermal_report.html")
except Exception as e:
    print("Note write_report SELV:", e)

# Also run enclosed case ambient 45C
print("\n=== RUNNING SIM 1B: SELV Power Tree + Coupled Electro-Thermal (2oz, 45C enclosed) ===")
setup_45 = build_selv_setup(45.0)
tree_45 = solve_electrothermal(snap_2oz, setup_45, setup_45.thermal)
sum_selv_45 = summarize_tree("SELV_2oz_45C_Enclosed", tree_45, setup_45)
print(f"SELV 45C peak T = {sum_selv_45['thermal']['t_max_c']} C (+{sum_selv_45['thermal']['dt_rise_c']} C)")

# Save SELV thermal arrays for plotting
np.savez(OUT_DIR / "selv_thermal_25c.npz", x=tree_25.thermal.x, y=tree_25.thermal.y, temps=tree_25.thermal.temps)

# =====================================================================
# 2. AC 220V HIGH-CURRENT ELECTRO-THERMAL (2oz vs 1oz COMPARISON)
# =====================================================================
def build_hv_setup(ch1_a, ch2_a, ch3_a, ambient_c=25.0):
    vrms = [
        Vrm(name="AC_MAINS_J1", output=PinRef("J1", "$2N38", ["1"]), ground=PinRef("J1", "HV_N", ["2"]),
            voltage=220.0, kind="source", current_limit_a=16.0),
    ]
    links = [
        DcLink(name="F1_Fuse10A", side_a=PinRef("F1", "$2N38", ["1"]), side_b=PinRef("F1", "HV_L_FUSED", ["2"]), resistance=0.010),
        DcLink(name="K1_Contact", side_a=PinRef("K1", "HV_L_FUSED", ["1"]), side_b=PinRef("K1", "$4N277", ["3"]), resistance=0.030),
        DcLink(name="K2_Contact", side_a=PinRef("K2", "HV_L_FUSED", ["1"]), side_b=PinRef("K2", "$4N290", ["3"]), resistance=0.030),
        DcLink(name="K3_Contact", side_a=PinRef("K3", "HV_L_FUSED", ["1"]), side_b=PinRef("K3", "$4N303", ["3"]), resistance=0.030),
    ]
    loads = []
    if ch1_a > 0:
        loads.append(Load(name="J2_CH1_Load", supply=PinRef("J2", "$4N277", ["1"]), ground=PinRef("J2", "HV_N", ["2"]), current=ch1_a))
    if ch2_a > 0:
        loads.append(Load(name="J3_CH2_Load", supply=PinRef("J3", "$4N290", ["1"]), ground=PinRef("J3", "HV_N", ["2"]), current=ch2_a))
    if ch3_a > 0:
        loads.append(Load(name="J4_CH3_Load", supply=PinRef("J4", "$4N303", ["1"]), ground=PinRef("J4", "HV_N", ["2"]), current=ch3_a))
    # Component heat = False so we measure PURE PCB copper + contact/fuse Joule heating (loads are external 220V appliances plugged into J2/J3/J4, NOT heating the PCB!)
    thermal = ThermalSettings(enabled=True, ambient_c=ambient_c, iterations=4, airflow_m_s=0.0, grid_mm=1.2, component_heat=False, max_temp_c=85.0, max_rise_c=35.0)
    settings = SolveSettings(max_edge_mm=1.0)
    return PISetup(vrms=vrms, loads=loads, links=links, settings=settings, via_current_limit_a=1.0, thermal=thermal)

print("\n=== RUNNING SIM 2A: AC 220V 10A Distributed (3.33A x 3) @ 2oz ===")
hv_dist_setup = build_hv_setup(3.333, 3.333, 3.334, 25.0)
tree_hv_dist_2oz = solve_electrothermal(snap_2oz, hv_dist_setup, hv_dist_setup.thermal)
sum_hv_dist_2oz = summarize_tree("HV_10A_3CH_2oz", tree_hv_dist_2oz, hv_dist_setup)
print(json.dumps(sum_hv_dist_2oz, indent=2))

print("\n=== RUNNING SIM 2B: AC 220V 10A Worst-Case Single Farthest Channel K3 (J4) @ 2oz ===")
hv_k3_setup = build_hv_setup(0.0, 0.0, 10.0, 25.0)
tree_hv_k3_2oz = solve_electrothermal(snap_2oz, hv_k3_setup, hv_k3_setup.thermal)
sum_hv_k3_2oz = summarize_tree("HV_10A_K3_2oz", tree_hv_k3_2oz, hv_k3_setup)
print(json.dumps(sum_hv_k3_2oz, indent=2))
np.savez(OUT_DIR / "hv_thermal_k3_2oz.npz", x=tree_hv_k3_2oz.thermal.x, y=tree_hv_k3_2oz.thermal.y, temps=tree_hv_k3_2oz.thermal.temps)

try:
    write_report(OUT_DIR / "kipi_hv_ac_10a_report.html", tree_hv_k3_2oz, {}, snap_2oz, hv_k3_setup)
    print("Wrote kipi_hv_ac_10a_report.html")
except Exception as e:
    print("Note write_report HV:", e)

print("\n=== RUNNING SIM 2C: AC 220V 10A K3 Comparison @ 1oz (proving why 2oz is mandatory) ===")
snap_1oz, _ = load_snap(0.035)
tree_hv_k3_1oz = solve_electrothermal(snap_1oz, hv_k3_setup, hv_k3_setup.thermal)
sum_hv_k3_1oz = summarize_tree("HV_10A_K3_1oz", tree_hv_k3_1oz, hv_k3_setup)
print(f"HV 10A K3 @ 1oz: T_max={sum_hv_k3_1oz['thermal']['t_max_c']} C (+{sum_hv_k3_1oz['thermal']['dt_rise_c']} C) vs 2oz: T_max={sum_hv_k3_2oz['thermal']['t_max_c']} C (+{sum_hv_k3_2oz['thermal']['dt_rise_c']} C)")

# =====================================================================
# 3. AC PDN IMPEDANCE SWEEP (1 kHz - 100 MHz) ON +3V3 & +5V
# =====================================================================
print("\n=== RUNNING SIM 3A: AC PDN Impedance Sweep (+3V3 rail -> U1 ESP32-S3, U9 CH340C) ===")
ac_3v3 = solve_ac(snap_2oz, setup_25, "U3_3V3", "GND", dc_result=tree_25)
ac_summary = {}
for label, ac_res in [("3V3", ac_3v3)]:
    p_out = []
    for pr in ac_res.probes:
        wz, wf = pr.worst(ac_res.freqs)
        tr = pr.transient(ac_res.freqs, ac_res.bandwidth_hz, ac_res.load_line_ohm)
        tr_info = None
        if tr is not None:
            tr_info = {k: round(float(getattr(tr, k)), 5) for k in dir(tr) if not k.startswith('_') and isinstance(getattr(tr, k), (int, float, np.floating))}
        p_out.append({
            "name": pr.name, "passed": pr.passed(ac_res.freqs),
            "target_ohm": pr.target_ohm, "target_hz": pr.target_hz,
            "worst_z_ohm": round(wz, 5), "worst_f_hz": round(wf, 1),
            "z_10khz": round(float(np.interp(1e4, ac_res.freqs, pr.mag)), 5),
            "z_100khz": round(float(np.interp(1e5, ac_res.freqs, pr.mag)), 5),
            "z_1mhz": round(float(np.interp(1e6, ac_res.freqs, pr.mag)), 5),
            "z_10mhz": round(float(np.interp(1e7, ac_res.freqs, pr.mag)), 5),
            "z_50mhz": round(float(np.interp(5e7, ac_res.freqs, pr.mag)), 5),
            "transient": tr_info,
        })
    ac_summary[label] = {
        "caps_used": ac_res.caps, "missing_caps": ac_res.missing_caps,
        "plane_cap_pf": round(ac_res.plane_capacitance_f * 1e12, 2),
        "warnings": ac_res.warnings, "bias_note": ac_res.bias_note,
        "probes": p_out,
    }
    np.savez(OUT_DIR / f"ac_pdn_{label.lower()}.npz", freqs=ac_res.freqs,
             **{p.name: p.mag for p in ac_res.probes})
    try:
        write_ac_report(OUT_DIR / f"kipi_ac_pdn_{label.lower()}_report.html", ac_res, snap_2oz, setup_25)
    except Exception as e:
        print(f"Note write_ac_report {label}:", e)

print("\n=== RUNNING SIM 3B: AC PDN Impedance Sweep (+5V rail -> U3 input, K1 coil) ===")
ac_5v = solve_ac(snap_2oz, setup_25, "PS1_5V", "GND", dc_result=tree_25)
p_out5 = []
for pr in ac_5v.probes:
    wz, wf = pr.worst(ac_5v.freqs)
    tr = pr.transient(ac_5v.freqs, ac_5v.bandwidth_hz, ac_5v.load_line_ohm)
    tr_info = None
    if tr is not None:
        tr_info = {k: round(float(getattr(tr, k)), 5) for k in dir(tr) if not k.startswith('_') and isinstance(getattr(tr, k), (int, float, np.floating))}
    p_out5.append({
        "name": pr.name, "passed": pr.passed(ac_5v.freqs),
        "target_ohm": pr.target_ohm, "target_hz": pr.target_hz,
        "worst_z_ohm": round(wz, 5), "worst_f_hz": round(wf, 1),
        "z_10khz": round(float(np.interp(1e4, ac_5v.freqs, pr.mag)), 5),
        "z_100khz": round(float(np.interp(1e5, ac_5v.freqs, pr.mag)), 5),
        "z_1mhz": round(float(np.interp(1e6, ac_5v.freqs, pr.mag)), 5),
        "z_10mhz": round(float(np.interp(1e7, ac_5v.freqs, pr.mag)), 5),
        "transient": tr_info,
    })
ac_summary["5V"] = {
    "caps_used": ac_5v.caps, "missing_caps": ac_5v.missing_caps,
    "plane_cap_pf": round(ac_5v.plane_capacitance_f * 1e12, 2),
    "warnings": ac_5v.warnings, "bias_note": ac_5v.bias_note,
    "probes": p_out5,
}
np.savez(OUT_DIR / "ac_pdn_5v.npz", freqs=ac_5v.freqs, **{p.name: p.mag for p in ac_5v.probes})
try:
    write_ac_report(OUT_DIR / "kipi_ac_pdn_5v_report.html", ac_5v, snap_2oz, setup_25)
except Exception as e:
    print("Note write_ac_report 5V:", e)

print(json.dumps(ac_summary, indent=2))

all_results = {
    "orig_epro2_copper_mm": orig_cu,
    "simulated_copper_mm": 0.070,
    "selv_2oz_25c": sum_selv_25,
    "selv_2oz_45c": sum_selv_45,
    "hv_10a_3ch_2oz": sum_hv_dist_2oz,
    "hv_10a_k3_2oz": sum_hv_k3_2oz,
    "hv_10a_k3_1oz": sum_hv_k3_1oz,
    "ac_pdn": ac_summary,
}
(OUT_DIR / "gate7_kipi_results.json").write_text(json.dumps(all_results, indent=2), encoding="utf-8")
print("\nALL GATE 7 KIPI FEM SIMULATIONS COMPLETE -> kipi/gate7_kipi_results.json")
