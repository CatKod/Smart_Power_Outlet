import inspect
from kipi.sources.easyeda_pro.source import EasyedaProSource
from kipi.dc.pi.model import PISetup
from kipi.dc.thermal.model import ThermalSettings
from kipi.ac.model import ACSettings
from kipi.ac.solver.sweep import solve_ac
from kipi.dc.report.html import write_report
from kipi.ac.html_report import write_ac_report

print("PISetup fields:", list(PISetup.__dataclass_fields__.keys()))
print("ThermalSettings fields:", list(ThermalSettings.__dataclass_fields__.keys()))
print("ACSettings fields:", list(ACSettings.__dataclass_fields__.keys()))
print("solve_ac sig:", inspect.signature(solve_ac))
print("write_report sig:", inspect.signature(write_report))
print("write_ac_report sig:", inspect.signature(write_ac_report))

snap = EasyedaProSource(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\source\SmartOutlet_v2_gate6.epro2').load()
for ref in ['PS1','U3','U1','U9','CN1B','J_I2C','J_EXP_3V3','J_EXP_GND','K1','K2','K3','Q1','Q2','Q3','F1','J1','J2','J3','J4','C1','C2','C3','C4','C8','C9','C10','C11','C12']:
    ps = [(p.number, p.net) for p in snap.pads if p.footprint == ref]
    print(f"  {ref:10s}: {ps[:10]}")
