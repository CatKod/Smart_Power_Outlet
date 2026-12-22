import json, math

raw = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\drc_after_pour.json', encoding='utf-8').read()
o, _ = json.JSONDecoder().raw_decode(raw[raw.find('{'):])
res = o.get('result', {})
print("DRC passed:", res.get('passed'))
total = 0
for grp in res.get('violations', []):
    for sub in grp.get('list', []):
        items = sub.get('list', [])
        if not items: continue
        etype = items[0].get('errorType')
        eobj = items[0].get('errorObjType')
        total += len(items)
        print(f"  [{etype}] {eobj}: {len(items)}")
        for it in items[:15]:
            o1 = f"{it.get('obj1',{}).get('typeName','')}{it.get('obj1',{}).get('suffix','')}"
            o2 = f"{it.get('obj2',{}).get('typeName','')}{it.get('obj2',{}).get('suffix','')}"
            ex = it.get('explanation', {})
            print(f"     - {it.get('layer')} | {o1} <-> {o2} | pos={it.get('pos')} | {ex.get('str')} {ex.get('param')}")
print("TOTAL DRC ITEMS:", total)

# Check which U1.41 EPADs are clear on Bottom Layer for GND thermal vias
b = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_solve.json', encoding='utf-8'))
bot_tracks = [t for t in b['copper']['lines'] if t['layer'] == 2 and t.get('net') != 'GND']
def seg_d(px, py, x1, y1, x2, y2):
    dx, dy = x2-x1, y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1, py-y1)
    t = max(0.0, min(1.0, ((px-x1)*dx + (py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx), py-(y1+t*dy))

print("\n=== U1.41 THERMAL VIA CLEARANCE CHECK (need >= 26 mil from non-GND bottom tracks) ===")
for c in b['components']:
    if c['designator'] == 'U1':
        for p in c['pads']:
            if str(p.get('padNumber')) == '41':
                md = 9999.0
                for t in bot_tracks:
                    d = seg_d(p['x'], p['y'], t['startX'], t['startY'], t['endX'], t['endY']) - t.get('lineWidth',10)/2.0
                    if d < md: md = d
                print(f"  U1.41 ({p['x']:.1f}, {p['y']:.1f}): min_bot_clr={md:.1f} mil -> {'CLEAR' if md >= 26 else 'BLOCKED'}")
