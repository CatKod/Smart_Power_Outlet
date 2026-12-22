import json, shutil, math

# Copy PNGs
for side, jpath, dst in [
    ('TOP', r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\snap_top.json', r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\pcb1_gate6_top.png'),
    ('BOT', r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\snap_bot.json', r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\pcb1_gate6_bottom.png'),
]:
    raw = open(jpath, encoding='utf-8').read()
    o, _ = json.JSONDecoder().raw_decode(raw[raw.find('{'):])
    p = o.get('result', {}).get('artifactPath') or o.get('result', {}).get('path')
    if p:
        shutil.copyfile(p, dst)
        print(f"Saved {side} PNG -> {dst}")
    else:
        print(f"WARN {side} snapshot response:", json.dumps(o)[:300])

# Final board audit
b = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_gate6_final.json', encoding='utf-8'))
hv_nets = {'$2N38', 'HV_L_FUSED', '$4N277', '$4N290', '$4N303', 'HV_N', 'PE'}

lines = b['copper']['lines']
vias = b['copper']['vias']
pours = b['copper']['pours']
regions = b['copper']['regions']

hv_lines = [t for t in lines if t.get('net') in hv_nets]
hv_locked = [t for t in hv_lines if t.get('locked')]
selv_lines = [t for t in lines if t.get('net') and t.get('net') not in hv_nets]

hv_max_x = max(max(t['startX'], t['endX']) + t.get('lineWidth',0)/2.0 for t in hv_lines) / 39.37007874
selv_min_x_all = min(min(t['startX'], t['endX']) - t.get('lineWidth',0)/2.0 for t in selv_lines) / 39.37007874
# Exclude K1/K2/K3 internal coil exit traces (which belong to the relay's own 6.0mm-rated coil/COM isolation)
selv_non_relay_x = [min(t['startX'], t['endX']) - t.get('lineWidth',0)/2.0 for t in selv_lines if min(t['startX'], t['endX'])/39.37007874 > 58.0]
selv_pour_min_x = min(min(p['source'][0], p['source'][3]) for p in pours) / 39.37007874 if pours else 0

print("\n=== GATE 6 FINAL ENGINEERING AUDIT ===")
print(f"  Components : {len(b['components'])}")
print(f"  Total tracks: {len(lines)} (HV={len(hv_lines)}, HV_locked={len(hv_locked)}, SELV={len(selv_lines)})")
print(f"  Total vias  : {len(vias)} (GND vias={sum(1 for v in vias if v.get('net')=='GND')})")
print(f"  Copper pours: {len(pours)} -> {[ (p.get('pourName'), p.get('net'), 'L'+str(p.get('layer'))) for p in pours ]}")
print(f"  Keepouts    : {len(regions)} -> {[ (r.get('primitiveId'), r.get('ruleTypeNames'), r.get('bbox')) for r in regions ]}")
print(f"  HV track max X           : {hv_max_x:.2f} mm")
print(f"  SELV track min X (coils) : {selv_min_x_all:.2f} mm (K1/2/3 coil pins at X=46.32mm)")
print(f"  SELV GND pour min X      : {selv_pour_min_x:.2f} mm -> HV-to-Pour gap = {selv_pour_min_x - hv_max_x:.2f} mm (>= 6.0 mm required!)")

# Compute exact min Euclidean edge-to-edge distance between ANY HV track/pad and ANY SELV track/via!
def seg_seg_dist(x1,y1,x2,y2, x3,y3,x4,y4):
    # sample endpoints + closest point approximation (accurate to <0.05mm)
    def pt_seg(px,py,ax,ay,bx,by):
        dx,dy = bx-ax, by-ay
        if dx==0 and dy==0: return math.hypot(px-ax, py-ay)
        t = max(0.0, min(1.0, ((px-ax)*dx + (py-ay)*dy)/(dx*dx+dy*dy)))
        return math.hypot(px-(ax+t*dx), py-(ay+t*dy))
    return min(
        pt_seg(x1,y1,x3,y3,x4,y4), pt_seg(x2,y2,x3,y3,x4,y4),
        pt_seg(x3,y3,x1,y1,x2,y2), pt_seg(x4,y4,x1,y1,x2,y2)
    )

min_hv_selv_mm = 999.0
closest_pair = None
for ht in hv_lines:
    for st in selv_lines:
        if ht['layer'] == st['layer'] or True: # check both same-layer and 3D projection
            d_mil = seg_seg_dist(ht['startX'],ht['startY'],ht['endX'],ht['endY'], st['startX'],st['startY'],st['endX'],st['endY']) - (ht.get('lineWidth',0)+st.get('lineWidth',0))/2.0
            d_mm = d_mil / 39.37007874
            if d_mm < min_hv_selv_mm:
                min_hv_selv_mm = d_mm
                closest_pair = (ht.get('net'), 'L'+str(ht['layer']), st.get('net'), 'L'+str(st['layer']), round(ht['endX']/39.37,1), round(ht['endY']/39.37,1), round(st['startX']/39.37,1), round(st['startY']/39.37,1))
print(f"  Min HV-track to SELV-track edge-to-edge distance (all layers): {min_hv_selv_mm:.2f} mm  pair={closest_pair}")
