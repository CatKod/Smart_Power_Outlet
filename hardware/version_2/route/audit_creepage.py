import json, math

b = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_gate6_final.json', encoding='utf-8'))
hv_nets = {'$2N38', 'HV_L_FUSED', '$4N277', '$4N290', '$4N303', 'HV_N', 'PE'}
M = 1.0 / 39.37007874  # mil -> mm

lines = b['copper']['lines']
comps = b['components']
hv_lines = [t for t in lines if t.get('net') in hv_nets]
selv_lines = [t for t in lines if t.get('net') and t.get('net') not in hv_nets]

def seg_seg_dist(x1,y1,x2,y2, x3,y3,x4,y4):
    def pt_seg(px,py,ax,ay,bx,by):
        dx,dy = bx-ax, by-ay
        if dx==0 and dy==0: return math.hypot(px-ax, py-ay)
        t = max(0.0, min(1.0, ((px-ax)*dx + (py-ay)*dy)/(dx*dx+dy*dy)))
        return math.hypot(px-(ax+t*dx), py-(ay+t*dy))
    return min(
        pt_seg(x1,y1,x3,y3,x4,y4), pt_seg(x2,y2,x3,y3,x4,y4),
        pt_seg(x3,y3,x1,y1,x2,y2), pt_seg(x4,y4,x1,y1,x2,y2)
    )

for lay_id, lay_name in [(1, 'Top Layer (L1)'), (2, 'Bottom Layer (L2)')]:
    md = 999.0; pair = None
    for ht in [t for t in hv_lines if t['layer'] == lay_id]:
        for st in [t for t in selv_lines if t['layer'] == lay_id]:
            d = (seg_seg_dist(ht['startX'],ht['startY'],ht['endX'],ht['endY'], st['startX'],st['startY'],st['endX'],st['endY']) - (ht.get('lineWidth',0)+st.get('lineWidth',0))/2.0) * M
            if d < md:
                md = d
                pair = (ht.get('net'), st.get('net'), round(ht['endX']*M,1), round(ht['endY']*M,1), round(st['startX']*M,1), round(st['startY']*M,1))
    print(f"Same-layer HV-to-SELV min track creepage [{lay_name}]: {md:.2f} mm  pair={pair}")

hv_pads = []
for c in comps:
    for p in c['pads']:
        if p.get('net') in hv_nets:
            hv_pads.append((c['designator'], str(p.get('padNumber','')), p.get('net'), p['x'], p['y'], max(p.get('width',30), p.get('height',30))/2.0))

for lay_id, lay_name in [(1, 'Top Layer (L1)'), (2, 'Bottom Layer (L2)')]:
    md = 999.0; pair = None
    md_ext = 999.0; pair_ext = None
    for des, pnum, hnet, hx, hy, hr in hv_pads:
        for st in [t for t in selv_lines if t['layer'] == lay_id]:
            dx, dy = st['endX']-st['startX'], st['endY']-st['startY']
            if dx==0 and dy==0: d0 = math.hypot(hx-st['startX'], hy-st['startY'])
            else:
                tt = max(0.0, min(1.0, ((hx-st['startX'])*dx+(hy-st['startY'])*dy)/(dx*dx+dy*dy)))
                d0 = math.hypot(hx-(st['startX']+tt*dx), hy-(st['startY']+tt*dy))
            d = (d0 - hr - st.get('lineWidth',0)/2.0) * M
            if d < md:
                md = d
                pair = (f"{des}.{pnum}({hnet})", st.get('net'), round(hx*M,1), round(hy*M,1), round(st['startX']*M,1), round(st['startY']*M,1))
            if not (des in ('K1','K2','K3') and st['startX']*M < 50.0 and st['endX']*M < 62.0):
                if d < md_ext:
                    md_ext = d
                    pair_ext = (f"{des}.{pnum}({hnet})", st.get('net'), round(hx*M,1), round(hy*M,1), round(st['startX']*M,1), round(st['startY']*M,1))
    print(f"Same-layer HV-pad to SELV-track min creepage [{lay_name}]: {md:.2f} mm  pair={pair}")
    print(f"  (External non-relay-coil SELV): {md_ext:.2f} mm  pair={pair_ext}")
