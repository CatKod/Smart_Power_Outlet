from kipi.sources.easyeda_pro.source import EasyedaProSource
import inspect
from kipi.ac.solver import sweep as ac_sweep
from kipi.dc.report import html as dc_html
from kipi.ac import html_report as ac_html

snap = EasyedaProSource(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\source\SmartOutlet_v2_gate6.epro2').load()
print("=== BOARD SNAPSHOT AUDIT ===")
print("board_name:", snap.board_name, "| format:", snap.format_name)
print("ASSUMED WARNINGS:", snap.assumed)
print("Stackup attrs:", [a for a in dir(snap.stackup) if not a.startswith('_')])
print("Stackup copper:", snap.stackup.copper)
print("Stackup dielectrics:", snap.stackup.dielectrics)
print(f"Tracks: {len(snap.tracks)} | Vias: {len(snap.vias)} | Pads: {len(snap.pads)} | Zones: {len(snap.zones)} | Footprints: {len(snap.footprints)}")

nets = sorted({p.net for p in snap.pads if p.net})
for n in nets:
    if any(k in n.upper() for k in ['5V','3V3','GND','HV','PE','VBUS','$2N38','$4N277','$4N290','$4N303']):
        pads = [f"{p.footprint}.{p.number}" for p in snap.pads if p.net == n]
        print(f"  NET {n:14s} ({len(pads):2d} pads): {', '.join(pads[:16])}")

print("\n=== SOLVER SIGNATURES ===")
print("ac_sweep funcs:", [n for n, v in inspect.getmembers(ac_sweep, inspect.isfunction) if not n.startswith('_')])
print("dc_html funcs:", [n for n, v in inspect.getmembers(dc_html, inspect.isfunction) if not n.startswith('_')])
print("ac_html funcs:", [n for n, v in inspect.getmembers(ac_html, inspect.isfunction) if not n.startswith('_')])
