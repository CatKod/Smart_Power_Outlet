import json

d = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\sch_update_result.json', encoding='utf-8'))
nl = json.loads(d['value']['netlist'])
comps = nl['components']
print(f"Total components in netlist: {len(comps)} (expected 77)")
by_des = {}
for uid, obj in comps.items():
    p = obj.get('props', {})
    des = p.get('Designator', uid)
    by_des[des] = (p, obj.get('pins', {}))

print("D_ESD present:", 'D_ESD' in by_des)
targets = ['J1','J2','J3','J4','F1','U2','U4','U5','Q1','Q2','Q3','Q9','Q10','Q_LV1','Q_LV2','TC1','R8','R11']
print("\n=== TARGET PIN CONNECTIVITY ===")
for t in targets:
    if t not in by_des:
        print(f"  MISSING: {t}")
        continue
    p, pins = by_des[t]
    fp = p.get('Footprint Name') or p.get('Supplier Footprint') or p.get('Footprint','')
    mp = p.get('Manufacturer Part','')
    lcsc = p.get('Supplier Part','')
    print(f"  {t:6s} | {mp:22s} | {lcsc:10s} | fp={fp}")
    for k, v in sorted(pins.items()):
        print(f"      pin {k:4s} -> {v}")

# Check for any single-pin nets (unconnected pins!)
net_pins = {}
for des, (p, pins) in by_des.items():
    for pin_num, net in pins.items():
        if not net:
            continue
        net_pins.setdefault(net, []).append(f"{des}.{pin_num}")

single = {n: ps for n, ps in net_pins.items() if len(ps) < 2}
print(f"\nSingle-pin nets ({len(single)}):")
for n, ps in sorted(single.items()):
    print(f"  {n}: {ps}")
