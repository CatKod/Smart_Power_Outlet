from pathlib import Path
from kipi.sources.easyeda_pro.source import EasyedaProSource
from kipi.dc.pi.model import PISetup, Vrm, Load, PinRef
from kipi.dc.solver.setup import SolveSettings
from kipi.dc.pi.tree import solve_tree

snap = EasyedaProSource(Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\fab\SmartOutlet_v2_gate8_final.epro2')).load()
print("=== KIPI READBACK OF GATE 8 .epro2 (NO MANUAL OVERRIDE!) ===")
for c in snap.stackup.copper:
    print(f"  {c.name}: thickness_mm = {c.thickness_mm:.5f} mm ({c.thickness_mm/0.035:.2f} oz)")
for d in snap.stackup.dielectrics:
    print(f"  Dielectric {d.material}: thickness_mm = {d.thickness_mm:.5f} mm, Er = {d.epsilon_r}")
print(f"  Total board thickness_mm = {snap.stackup.board_thickness_mm:.3f} mm")

setup = PISetup(
    vrms=[Vrm(name="PS1_5V", output=PinRef("PS1","+5V",["4"]), ground=PinRef("PS1","GND",["3"]), voltage=5.0, kind="source")],
    loads=[Load(name="K1", supply=PinRef("K1","+5V",["5"]), ground=PinRef("Q1","GND",["2"]), current=0.1)],
    settings=SolveSettings(max_edge_mm=1.0),
)
tree = solve_tree(snap, setup)
print("  KiPI GND warnings (dead islands check):", tree.warnings)
