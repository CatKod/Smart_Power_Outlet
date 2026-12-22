import json, pathlib

MM2MIL = 39.37007874
d = json.loads(pathlib.Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_placed.json").read_text(encoding="utf-8"))
hv_parts = {"J1","J2","J3","J4","F1","RV1","PS1","K1","K2","K3"}
hv_nets = {}
for c in sorted(d["components"], key=lambda x: x["designator"]):
    des = c["designator"]
    if des in hv_parts:
        print(f"=== {des} @ ({c['x']/MM2MIL:.2f}, {c['y']/MM2MIL:.2f}) mm, rot={c['rotation']} ===")
        for p in c["pads"]:
            net = p.get("net") or ""
            px, py = p["x"] / MM2MIL, p["y"] / MM2MIL
            print(f"  pad {p['padNumber']:2s} | net={net:12s} | ({px:6.2f}, {py:6.2f}) mm | ({p['x']:7.1f}, {p['y']:7.1f}) mil")
            if net and net not in ("+5V", "GND") and not net.startswith("$4N274") and not net.startswith("$4N287") and not net.startswith("$4N300"):
                hv_nets.setdefault(net, []).append((des, p["padNumber"], round(px, 2), round(py, 2), round(p["x"], 1), round(p["y"], 1)))

print("\n=== ALL HV NETS TO EXCLUDE & ROUTE MANUALLY ===")
for net, pts in sorted(hv_nets.items()):
    print(f"  {net:14s}: {pts}")
