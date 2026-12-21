import json
b = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_solve.json', encoding='utf-8'))
print("=== U1 EPAD (41) PADS ===")
for c in b['components']:
    if c['designator'] == 'U1':
        for p in c['pads']:
            if str(p.get('padNumber')) == '41':
                print(f"  U1.41 at ({p['x']:.1f}, {p['y']:.1f}) w={p.get('width')} h={p.get('height')}")

print("\n=== OBJECTS NEAR U3 TAB (X=3000..3600, Y=3300..3950) ===")
for c in b['components']:
    bb = c.get('bbox') or {}
    if bb and bb.get('maxX',0) > 2950 and bb.get('minX',9999) < 3600 and bb.get('maxY',0) > 3300 and bb.get('minY',9999) < 3950:
        print(f"  COMP {c['designator']:8s}: X={bb['minX']:.0f}..{bb['maxX']:.0f}, Y={bb['minY']:.0f}..{bb['maxY']:.0f}")
for t in b['copper']['lines']:
    if t['layer'] == 1:
        if max(t['startX'],t['endX']) > 3050 and min(t['startX'],t['endX']) < 3500 and max(t['startY'],t['endY']) > 3400 and min(t['startY'],t['endY']) < 3900:
            print(f"  TOP TRACK {t.get('net'):10s}: ({t['startX']:.0f},{t['startY']:.0f})->({t['endX']:.0f},{t['endY']:.0f}) w={t.get('lineWidth')}")
