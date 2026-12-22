import json, math, os

MIL = 39.37007874
DUMP = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\pcb_vn_diy_dump.json'
d = json.load(open(DUMP, encoding='utf-8'))

hv_nets = {'$2N38', 'HV_L_FUSED', '$4N277', '$4N290', '$4N303', 'HV_N', 'PE'}
l_nets = {'$2N38', 'HV_L_FUSED', '$4N277', '$4N290', '$4N303'}

hv_pads, selv_pads = [], []
for c in d['components']:
    des = c.get('designator', '')
    for p in c.get('pads', []):
        net = p.get('net', '')
        if not net: continue
        x, y = p['x']/MIL, p['y']/MIL
        r = max(p.get('width', 0), p.get('height', 0)) / (2.0 * MIL)
        if net in hv_nets:
            hv_pads.append((des, net, x, y, r))
        else:
            selv_pads.append((des, net, x, y, r))

# 1. HV <-> SELV pad center & edge-to-edge (excluding internal K1-K3/PS1 package spacing)
min_hs_c = (999.0, None, None)
min_hs_e = (999.0, None, None)
for a in hv_pads:
    for b in selv_pads:
        if a[0] == b[0] and a[0] in ('K1', 'K2', 'K3', 'PS1'):
            continue
        dc = math.hypot(a[2]-b[2], a[3]-b[3])
        de = dc - a[4] - b[4]
        if dc < min_hs_c[0]: min_hs_c = (dc, a, b)
        if de < min_hs_e[0]: min_hs_e = (de, a, b)

# 2. L <-> N pad center & edge-to-edge
min_ln_c = (999.0, None, None)
min_ln_e = (999.0, None, None)
for a in hv_pads:
    if a[1] not in l_nets: continue
    for b in hv_pads:
        if b[1] != 'HV_N': continue
        dc = math.hypot(a[2]-b[2], a[3]-b[3])
        de = dc - a[4] - b[4]
        if dc < min_ln_c[0]: min_ln_c = (dc, a, b)
        if de < min_ln_e[0]: min_ln_e = (de, a, b)

# 3. HV pads to M3 holes (5.5, 5.5) and (5.5, 99.5) (hole OD 3.2mm, standoff keepout OD 6.5mm -> R=3.25)
m3_holes = [('H1', 5.5, 5.5), ('H3', 5.5, 99.5)]
min_m3 = (999.0, None, None)
for a in hv_pads:
    for hn, hx, hy in m3_holes:
        dc = math.hypot(a[2]-hx, a[3]-hy)
        de = dc - a[4] - 3.25  # to Ø6.5mm standoff edge
        if de < min_m3[0]: min_m3 = (de, a, (hn, hx, hy))

# 4. Exact HV component edge-to-edge mechanical gaps
def get_bb(des):
    for c in d['components']:
        if c.get('designator') == des:
            bb = c.get('bbox') or {}
            if 'minX' in bb:
                return (bb['minX']/MIL, bb['minY']/MIL, bb['maxX']/MIL, bb['maxY']/MIL)
    return None

def box_gap(b1, b2):
    dx = max(0.0, max(b1[0]-b2[2], b2[0]-b1[2]))
    dy = max(0.0, max(b1[1]-b2[3], b2[1]-b1[3]))
    if dx == 0 and dy == 0:
        ox = min(b1[2], b2[2]) - max(b1[0], b2[0])
        oy = min(b1[3], b2[3]) - max(b1[1], b2[1])
        return -min(ox, oy)
    return math.hypot(dx, dy) if (dx > 0 and dy > 0) else max(dx, dy)

hv_pairs = [
    ('J1','F1'), ('F1','PS1'), ('F1','J2'), ('F1','K1'),
    ('J1','J2'), ('J2','K1'), ('J3','K2'), ('J4','K3'),
    ('RV1','J4'), ('RV1','K3'), ('J1','RV1'), ('F1','RV1'),
    ('PS1','K1'),
]
print("=== EXACT HV MECHANICAL BODY GAPS (mm) ===")
gap_dict = {}
for a, b in hv_pairs:
    ba, bb = get_bb(a), get_bb(b)
    if ba and bb:
        g = box_gap(ba, bb)
        gap_dict[f"{a}<->{b}"] = round(g, 2)
        print(f"  {a:4s} <-> {b:4s} : {g:6.2f} mm")

print("\n=== ELECTRICAL CREEPAGE / CLEARANCE AUDIT ===")
print(f"Min HV <-> SELV pad center : {min_hs_c[0]:.2f} mm  ({min_hs_c[1][0]}.{min_hs_c[1][1]} <-> {min_hs_c[2][0]}.{min_hs_c[2][1]})")
print(f"Min HV <-> SELV pad edge   : {min_hs_e[0]:.2f} mm  ({min_hs_e[1][0]}.{min_hs_e[1][1]} <-> {min_hs_e[2][0]}.{min_hs_e[2][1]})")
print(f"Min L  <-> N    pad center : {min_ln_c[0]:.2f} mm  ({min_ln_c[1][0]}.{min_ln_c[1][1]} <-> {min_ln_c[2][0]}.{min_ln_c[2][1]})")
print(f"Min L  <-> N    pad edge   : {min_ln_e[0]:.2f} mm  ({min_ln_e[1][0]}.{min_ln_e[1][1]} <-> {min_ln_e[2][0]}.{min_ln_e[2][1]})")
print(f"Min HV pad <-> M3 standoff : {min_m3[0]:.2f} mm  ({min_m3[1][0]}.{min_m3[1][1]} <-> {min_m3[2][0]})")

# 5. Export mechanical/pcb_mechanical_coords.json synced to new layout!
mech_dir = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\mechanical'
os.makedirs(mech_dir, exist_ok=True)
key_des = ['J1','J2','J3','J4','F1','RV1','PS1','K1','K2','K3','CN1B','TC1','U1','U3','U9','SW1','SW2','LED_PWR','LED_R1','LED_R2','LED_R3','J_I2C','J_EXP_3V3','J_EXP_GND','J_EXP_SIG']
comps_out = {}
for c in d['components']:
    des = c.get('designator', '')
    if des in key_des:
        bb = c.get('bbox') or {}
        b_mm = {
            'minX': round(bb.get('minX',0)/MIL, 2),
            'minY': round(bb.get('minY',0)/MIL, 2),
            'maxX': round(bb.get('maxX',0)/MIL, 2),
            'maxY': round(bb.get('maxY',0)/MIL, 2),
        }
        comps_out[des] = {
            'x_mm': round(c['x']/MIL, 2),
            'y_mm': round(c['y']/MIL, 2),
            'rotation_deg': round(c.get('rotation', 0), 1),
            'bbox_mm': b_mm,
            'size_mm': [round(b_mm['maxX']-b_mm['minX'], 2), round(b_mm['maxY']-b_mm['minY'], 2)],
        }

mech_json = {
    'board': {
        'name': 'SmartOutlet_v2_VN_DIY',
        'width_mm': 170.0,
        'height_mm': 105.0,
        'thickness_mm': 1.6,
        'copper_weight_oz': 2.0,
        'corner_radius_mm': 3.0,
        'hv_selv_boundary_x_mm': 54.0,
        'm3_mounting_holes_mm': [[5.5, 5.5], [164.5, 5.5], [5.5, 99.5], [164.5, 99.5]],
        'antenna_keepout_mm': {'minX': 109.0, 'maxX': 134.0, 'minY': 98.0, 'maxY': 105.0},
    },
    'hv_body_gaps_mm': gap_dict,
    'components': comps_out,
}
mech_path = os.path.join(mech_dir, 'pcb_mechanical_coords.json')
with open(mech_path, 'w', encoding='utf-8') as f:
    json.dump(mech_json, f, indent=2)
print(f"\nSAVED -> {mech_path} ({len(comps_out)} key mechanical components)")
