import json, math

b = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_gate6_final.json', encoding='utf-8'))
M = 1.0 / 39.37007874
islands = [
    ("Island #1 (140 nodes)", 3686.0, 802.0),
    ("Island #2 (104 nodes)", 3174.0, 737.0),
    ("Island #3 ( 29 nodes)", 5354.0, 592.0),
]

def pt_seg(px,py,ax,ay,bx,by):
    dx,dy = bx-ax, by-ay
    if dx==0 and dy==0: return math.hypot(px-ax, py-ay)
    u = max(0.0, min(1.0, ((px-ax)*dx + (py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+u*dx), py-(ay+u*dy))

for name, cx, cy in islands:
    print(f"\n=== {name} center=({cx:.0f},{cy:.0f}) mil = ({cx*M:.2f},{cy*M:.2f}) mm ===")
    for c in b['components']:
        for p in c['pads']:
            d = math.hypot(p['x']-cx, p['y']-cy)
            if d < 120:
                print(f"  NEAR PAD: {c['designator']}.{p.get('padNumber')} net={p.get('net')} L{p.get('layer')} at ({p['x']:.1f},{p['y']:.1f}) dist={d:.1f}mil")
    for v in b['copper']['vias']:
        d = math.hypot(v['x']-cx, v['y']-cy)
        if d < 150:
            print(f"  NEAR VIA: net={v.get('net')} at ({v['x']:.1f},{v['y']:.1f}) dist={d:.1f}mil")
    # Check bottom layer clearance at center for a 24mil GND via
    min_bot = 999.0
    for t in b['copper']['lines']:
        if t['layer'] == 2 and t.get('net') != 'GND':
            d = pt_seg(cx, cy, t['startX'], t['startY'], t['endX'], t['endY']) - t.get('lineWidth',10)/2.0
            if d < min_bot: min_bot = d
    min_top = 999.0
    for t in b['copper']['lines']:
        if t['layer'] == 1 and t.get('net') != 'GND':
            d = pt_seg(cx, cy, t['startX'], t['startY'], t['endX'], t['endY']) - t.get('lineWidth',10)/2.0
            if d < min_top: min_top = d
    print(f"  Via clearance at center: min_top_nonGND={min_top:.1f}mil, min_bot_nonGND={min_bot:.1f}mil")
