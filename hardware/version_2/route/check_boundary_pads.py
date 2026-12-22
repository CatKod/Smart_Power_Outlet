import json
d = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_placed.json', encoding='utf-8'))
if 'result' in d: d = d['result']
hv_nets = {'$2N38', 'HV_L_FUSED', '$4N277', '$4N290', '$4N303', 'HV_N', 'PE'}

hv_max_x = 0
selv_min_x = 99999
border_pads = []
pads = d.get('pads', [])
if not pads and 'components' in d:
    for c in d['components']:
        for p in c.get('pads', []):
            p = dict(p); p['component'] = c.get('designator', c.get('name',''))
            pads.append(p)
print("Total pads:", len(pads))
for p in pads:
    x_mm = p['x'] / 39.37007874
    y_mm = p['y'] / 39.37007874
    net = p.get('net', '')
    comp = p.get('component', p.get('designator', ''))
    if net in hv_nets:
        hv_max_x = max(hv_max_x, x_mm)
    elif net:
        if x_mm < 68.0:
            border_pads.append((x_mm, y_mm, comp, p.get('number', p.get('padNumber','')), net))
            selv_min_x = min(selv_min_x, x_mm)

print(f"HV pads max X   = {hv_max_x:.2f} mm ({hv_max_x*39.37007874:.1f} mil)")
print(f"SELV pads min X = {selv_min_x:.2f} mm ({selv_min_x*39.37007874:.1f} mil)")
print("SELV pads with X < 68 mm:")
for row in sorted(border_pads):
    print(f"  X={row[0]:6.2f}mm ({row[0]*39.37007874:6.1f}mil) Y={row[1]:6.2f}mm  {row[2]}.{row[3]}  net={row[4]}")
