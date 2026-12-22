import json, math, subprocess

EXE = r'C:\Users\kimvi\.local\bin\easyeda.exe'
DOC = '4a4f36dcaad0929a'

def cli(args):
    p = subprocess.run([EXE] + args, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

# Load full copper dump (re-dump first so our 4 newly routed nets are included as obstacles!)
rc, out, err = cli(['pcb', 'dump', '--doc', DOC, '--include-copper'])
b, _ = json.JSONDecoder().raw_decode(out[out.find('{'):])

# Collect all non-GND obstacles on Top & Bottom
non_gnd_tracks = [t for t in b['copper']['lines'] if (t.get('net') or '') != 'GND']
all_vias = b['copper']['vias']
all_pads = []
for c in b['components']:
    for p in c['pads']:
        all_pads.append((p.get('net') or '', p['x'], p['y'], max(p.get('width',20),20)/2.0, max(p.get('height',20),20)/2.0, c['designator'], str(p.get('padNumber',''))))

def seg_d(px, py, x1, y1, x2, y2):
    dx, dy = x2-x1, y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1, py-y1)
    t = max(0.0, min(1.0, ((px-x1)*dx + (py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx), py-(y1+t*dy))

placed_vias = [(v['x'], v['y']) for v in all_vias]

def via_ok(x, y, min_clr=28.0, allow_gnd_pad=False):
    # Stay strictly inside SELV pour zone and clear of antenna keepout (4291..5275, 3850..4134)
    if x < 2380 or x > 6620 or y < 70 or y > 4060:
        return False
    if 4260 <= x <= 5305 and y >= 3830:
        return False
    for t in non_gnd_tracks:
        if seg_d(x, y, t['startX'], t['startY'], t['endX'], t['endY']) - t.get('lineWidth',10)/2.0 < min_clr:
            return False
    for vx, vy in placed_vias:
        if math.hypot(x-vx, y-vy) < 42.0:
            return False
    for net, px, py, hw, hh, des, pnum in all_pads:
        if allow_gnd_pad and net == 'GND':
            continue
        dx = max(0.0, abs(x - px) - hw)
        dy = max(0.0, abs(y - py) - hh)
        if math.hypot(dx, dy) < min_clr:
            return False
    return True

def find_nearest_via(cx, cy, max_r=180.0, step=15.0):
    best = None
    best_d = 1e9
    r = 0.0
    while r <= max_r:
        n_ang = max(1, int(2 * math.pi * r / step))
        for k in range(n_ang):
            ang = 2 * math.pi * k / n_ang
            x = round((cx + r * math.cos(ang)) / 5.0) * 5.0
            y = round((cy + r * math.sin(ang)) / 5.0) * 5.0
            if via_ok(x, y, min_clr=26.0):
                d = math.hypot(x - cx, y - cy)
                if d < best_d:
                    best_d = d
                    best = (x, y)
        if best:
            return best
        r += step
    return None

def place_via(x, y, label=""):
    rc, out, err = cli(['pcb', 'via', '--doc', DOC, '--net', 'GND', '--x', f'{x:.1f}', '--y', f'{y:.1f}', '--hole', '12', '--diameter', '24'])
    placed_vias.append((x, y))
    print(f"  GND VIA {label:16s} at ({x:.1f}, {y:.1f}) rc={rc}")

# 1. Update Antenna Keepout Y start from 3799 -> 3860 mil (clears U1_1 & U1_40 at Y=3814.8!)
print("=== 1. Update Antenna Keepout to Y=3860..4134 ===")
cli(['pcb', 'region', 'delete', '--doc', DOC, '--ids', 'deda5bc0e66804a4'])
rc, out, err = cli(['pcb', 'region', 'create', '--doc', DOC, '--layer', '12', '--rect', '4291,3860,5275,4134', '--rule', 'no-wires', '--rule', 'no-pours', '--rule', 'no-fills'])
print("  New antenna keepout rc=", rc)

# 2. U1.41 EPAD thermal vias (4 clear pads) + Top tie track across top row of U1.41
print("=== 2. U1.41 Thermal GND Vias + Tie Track ===")
for vx, vy in [(4649.6, 3565.9), (4704.7, 3565.9), (4649.6, 3510.8), (4759.8, 3455.7)]:
    if via_ok(vx, vy, min_clr=24.0, allow_gnd_pad=True):
        place_via(vx, vy, "U1_EPAD")
# Tie all 3 top EPAD pads together on Top Layer so (4759.8, 3565.9) bonds directly to (4704.7, 3565.9) & (4649.6, 3565.9)!
cli(['pcb', 'track', '--doc', DOC, '--net', 'GND', '--layer', '1', '--width', '16', '--x1', '4649.6', '--y1', '3565.9', '--x2', '4759.8', '--y2', '3565.9'])
cli(['pcb', 'track', '--doc', DOC, '--net', 'GND', '--layer', '1', '--width', '16', '--x1', '4649.6', '--y1', '3565.9', '--x2', '4649.6', '--y2', '3455.7'])
cli(['pcb', 'track', '--doc', DOC, '--net', 'GND', '--layer', '1', '--width', '16', '--x1', '4759.8', '--y1', '3565.9', '--x2', '4759.8', '--y2', '3455.7'])
print("  Added U1.41 Top GND tie bars")

# 3. Connect TC1_0 (5184.05, 283.7) & TC1_A1 (5222.44, 313.95) cleanly to Bottom/Top GND plane
print("=== 3. Connect isolated GND pockets (TC1, C11/C12, Q3, U5) ===")
# Bridge TC1_A1 -> TC1_0 on Top Layer (avoiding TC1 slot on right!)
cli(['pcb', 'track', '--doc', DOC, '--net', 'GND', '--layer', '1', '--width', '12', '--x1', '5222.4', '--y1', '313.9', '--x2', '5184.1', '--y2', '283.7'])
# Bridge TC1_0 left into open Bottom GND pour at (5100, 283.7)
cli(['pcb', 'track', '--doc', DOC, '--net', 'GND', '--layer', '2', '--width', '16', '--x1', '5184.1', '--y1', '283.7', '--x2', '5080.0', '--y2', '283.7'])

for label, cx, cy in [
    ("TC1_near", 5110, 310),
    ("C11_C12", 4275, 3680),
    ("C11_left", 4220, 3760),
    ("U1_1_near", 4360, 3815),
    ("U1_40_near", 5165, 3815),
    ("Q3_2_near", 2677, 825),
    ("U5_2_near", 3174, 737),
]:
    pt = find_nearest_via(cx, cy, max_r=160.0)
    if pt:
        place_via(pt[0], pt[1], label)
    else:
        print(f"  WARN: no clear via near {label} ({cx},{cy})")

# 4. General SELV GND Stitching Vias across open areas
print("=== 4. SELV GND Stitching Vias ===")
stitch_targets = [
    (2550, 3600), (2550, 2700), (2550, 1800), (2550, 900),
    (3400, 3100), (3400, 2000), (3400, 1100),
    (4500, 2700), (4500, 1500), (5700, 3400), (5700, 2400), (5700, 1200), (6450, 3200), (6450, 800)
]
for cx, cy in stitch_targets:
    pt = find_nearest_via(cx, cy, max_r=150.0, step=20.0)
    if pt:
        place_via(pt[0], pt[1], "STITCH")

# 5. Add U3 (AMS1117-3.3) Top Layer +3V3 Thermal Heatsink Pour (priority 0 so it carves out cleanly from GND_TOP_SELV!)
print("=== 5. U3 AMS1117 +3V3 Thermal Copper Pour (Top Layer) ===")
rc, out, err = cli(['pcb', 'pour', '--doc', DOC, '--net', '+3V3', '--layer', '1', '--name', 'U3_3V3_THERMAL', '--priority', '0', '--fill', 'solid', '--points', '[[3220,3560],[3560,3560],[3560,3840],[3220,3840]]'])
print("  U3 thermal pour rc=", rc, out[:300])

# 6. Rebuild all pours & Save
print("=== 6. Rebuild Pours & Save ===")
rc, out, err = cli(['pcb', 'pour-rebuild', '--doc', DOC])
print("  pour-rebuild rc=", rc)
cli(['pcb', 'save', '--doc', DOC])
