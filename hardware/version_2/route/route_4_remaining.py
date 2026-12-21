import json, heapq, math, subprocess

EXE = r'C:\Users\kimvi\.local\bin\easyeda.exe'
DOC = '4a4f36dcaad0929a'

board = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_solve.json', encoding='utf-8'))

# Grid resolution = 10 mil (0.254 mm) -> board 6693 x 4134 mil => 670 x 414 cells (tiny & super fast!)
STEP = 10.0
W = int(6693 // STEP) + 1
H = int(4134 // STEP) + 1

def seg_dist_sq(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return (px - x1)**2 + (py - y1)**2
    t = max(0.0, min(1.0, ((px - x1)*dx + (py - y1)*dy) / (dx*dx + dy*dy)))
    cx, cy = x1 + t*dx, y1 + t*dy
    return (px - cx)**2 + (py - cy)**2

# Gather obstacles per layer (1=TOP, 2=BOTTOM)
# Each obstacle: (net, kind, data)
pads = []
pad_map = {}
for c in board['components']:
    des = c['designator']
    for p in c['pads']:
        pnum = str(p.get('padNumber', ''))
        net = p.get('net') or ''
        lay = p.get('layer', 1)
        x, y = p['x'], p['y']
        w = max(p.get('width', 20), 20)
        h = max(p.get('height', 20), 20)
        rot = p.get('rotation', 0) % 180
        if 45 < rot < 135:
            w, h = h, w
        pads.append((net, lay, x, y, w/2.0, h/2.0, f"{des}.{pnum}"))
        pad_map[f"{des}.{pnum}"] = (x, y, lay, net)

tracks = []
for t in board.get('copper', {}).get('lines', []):
    tracks.append((t.get('net') or '', t['layer'], t['startX'], t['startY'], t['endX'], t['endY'], t.get('lineWidth', 10)/2.0))

vias = []
for v in board.get('copper', {}).get('vias', []):
    vias.append((v.get('net') or '', v['x'], v['y'], v.get('diameter', 24)/2.0))
print(f"Loaded {len(pads)} pads, {len(tracks)} tracks, {len(vias)} vias")

# Keepout rects (x0, y0, x1, y1) in mil: HV zone + Antenna Keepout + Board edge margin 25 mil
keepouts = [
    (0, 0, 2320, 4134),       # HV primary isolation zone
    (4280, 3785, 5290, 4134), # ESP32-S3 antenna keepout
]

def build_blocked(target_net, clr=10.5, tr_half=5.0, via_rad=12.0):
    # blocked[layer_idx][gx + gy*W] where layer_idx 0=TOP(1), 1=BOT(2)
    # via_blocked[gx + gy*W] for placing a new via
    b_top = bytearray(W * H)
    b_bot = bytearray(W * H)
    b_via = bytearray(W * H)
    m_tr = clr + tr_half
    m_via = clr + via_rad

    def mark_rect(arr, x0, y0, x1, y1):
        gx0 = max(0, int(math.floor(x0 / STEP)))
        gx1 = min(W - 1, int(math.ceil(x1 / STEP)))
        gy0 = max(0, int(math.floor(y0 / STEP)))
        gy1 = min(H - 1, int(math.ceil(y1 / STEP)))
        for gy in range(gy0, gy1 + 1):
            base = gy * W
            for gx in range(gx0, gx1 + 1):
                arr[base + gx] = 1

    # Board margin
    mark_rect(b_top, 0, 0, 30, 4134); mark_rect(b_bot, 0, 0, 30, 4134); mark_rect(b_via, 0, 0, 40, 4134)
    mark_rect(b_top, 6663, 0, 6693, 4134); mark_rect(b_bot, 6663, 0, 6693, 4134); mark_rect(b_via, 6653, 0, 6693, 4134)
    mark_rect(b_top, 0, 0, 6693, 30); mark_rect(b_bot, 0, 0, 6693, 30); mark_rect(b_via, 0, 0, 6693, 40)
    mark_rect(b_top, 0, 4104, 6693, 4134); mark_rect(b_bot, 0, 4104, 6693, 4134); mark_rect(b_via, 0, 4094, 6693, 4134)

    for x0, y0, x1, y1 in keepouts:
        mark_rect(b_top, x0-m_tr, y0-m_tr, x1+m_tr, y1+m_tr)
        mark_rect(b_bot, x0-m_tr, y0-m_tr, x1+m_tr, y1+m_tr)
        mark_rect(b_via, x0-m_via, y0-m_via, x1+m_via, y1+m_via)

    for net, lay, x, y, hw, hh, name in pads:
        if net == target_net:
            continue
        if lay in (1, 12):
            mark_rect(b_top, x-hw-m_tr, y-hh-m_tr, x+hw+m_tr, y+hh+m_tr)
        if lay in (2, 12):
            mark_rect(b_bot, x-hw-m_tr, y-hh-m_tr, x+hw+m_tr, y+hh+m_tr)
        mark_rect(b_via, x-hw-m_via, y-hh-m_via, x+hw+m_via, y+hh+m_via)

    for net, lay, x1, y1, x2, y2, hw in tracks:
        if net == target_net:
            continue
        arr = b_top if lay == 1 else b_bot
        r = hw + m_tr
        rv = hw + m_via
        gx0 = max(0, int(math.floor((min(x1,x2) - rv) / STEP)))
        gx1 = min(W - 1, int(math.ceil((max(x1,x2) + rv) / STEP)))
        gy0 = max(0, int(math.floor((min(y1,y2) - rv) / STEP)))
        gy1 = min(H - 1, int(math.ceil((max(y1,y2) + rv) / STEP)))
        r2, rv2 = r*r, rv*rv
        for gy in range(gy0, gy1 + 1):
            py = gy * STEP
            base = gy * W
            for gx in range(gx0, gx1 + 1):
                px = gx * STEP
                d2 = seg_dist_sq(px, py, x1, y1, x2, y2)
                if d2 <= r2:
                    arr[base + gx] = 1
                if d2 <= rv2:
                    b_via[base + gx] = 1

    for net, x, y, rad in vias:
        if net == target_net:
            continue
        r = rad + m_tr
        rv = rad + m_via
        mark_rect(b_top, x-r, y-r, x+r, y+r)
        mark_rect(b_bot, x-r, y-r, x+r, y+r)
        mark_rect(b_via, x-rv, y-rv, x+rv, y+rv)

    return [b_top, b_bot], b_via

def solve_astar(net, p1_name, p2_name):
    x1, y1, l1, _ = pad_map[p1_name]
    x2, y2, l2, _ = pad_map[p2_name]
    blocked, b_via = build_blocked(net)

    sx, sy = int(round(x1 / STEP)), int(round(y1 / STEP))
    tx, ty = int(round(x2 / STEP)), int(round(y2 / STEP))
    sl = 0 if l1 in (1, 12) else 1
    tl = 0 if l2 in (1, 12) else 1

    # Unblock immediate pad exit cells within 15 mil of start/end on pad's layer
    for (cx, cy, cl) in [(sx, sy, sl), (tx, ty, tl)]:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                nx, ny = cx+dx, cy+dy
                if 0 <= nx < W and 0 <= ny < H:
                    blocked[cl][ny*W + nx] = 0

    # Restrict search box for speed
    minx = max(230, min(sx, tx) - 120)
    maxx = min(W - 3, max(sx, tx) + 120)
    miny = max(3, min(sy, ty) - 120)
    maxy = min(H - 3, max(sy, ty) + 120)

    def h(x, y):
        dx, dy = abs(x - tx), abs(y - ty)
        return (min(dx, dy) * 1.414 + abs(dx - dy)) * STEP

    start = (sx, sy, sl)
    goal = (tx, ty, tl)
    pq = [(h(sx, sy), 0.0, sx, sy, sl)]
    g_score = {start: 0.0}
    parent = {}
    dirs = [(1,0,10.0),(-1,0,10.0),(0,1,10.0),(0,-1,10.0),
            (1,1,14.142),(1,-1,14.142),(-1,1,14.142),(-1,-1,14.142)]

    found = False
    while pq:
        f, g, x, y, l = heapq.heappop(pq)
        if (x, y, l) == goal:
            found = True
            break
        if g > g_score.get((x, y, l), 1e18):
            continue
        # Move on same layer
        arr = blocked[l]
        for dx, dy, cost in dirs:
            nx, ny = x + dx, y + dy
            if minx <= nx <= maxx and miny <= ny <= maxy:
                if arr[ny*W + nx] == 0:
                    ng = g + cost
                    st = (nx, ny, l)
                    if ng < g_score.get(st, 1e18):
                        g_score[st] = ng
                        parent[st] = (x, y, l)
                        heapq.heappush(pq, (ng + h(nx, ny), ng, nx, ny, l))
        # Via transition
        ol = 1 - l
        if b_via[y*W + x] == 0 and blocked[ol][y*W + x] == 0:
            ng = g + 180.0 # prefer fewer vias
            st = (x, y, ol)
            if ng < g_score.get(st, 1e18):
                g_score[st] = ng
                parent[st] = (x, y, l)
                heapq.heappush(pq, (ng + h(x, y), ng, x, y, ol))

    if not found:
        return None

    # Reconstruct & compress collinear points
    path = []
    cur = goal
    while cur != start:
        path.append(cur)
        cur = parent[cur]
    path.append(start)
    path.reverse()

    segs = []
    new_vias = []
    # Exact start pad connection
    p0x, p0y = x1, y1
    i = 0
    while i < len(path) - 1:
        ax, ay, al = path[i]
        bx, by, bl = path[i+1]
        if al != bl:
            vx, vy = ax * STEP, ay * STEP
            new_vias.append((vx, vy))
            i += 1
            continue
        # Merge collinear run on same layer
        dx, dy = bx - ax, by - ay
        j = i + 1
        while j + 1 < len(path):
            cx, cy, cl = path[j]
            nx, ny, nl = path[j+1]
            if nl == al and (nx - cx) == dx and (ny - cy) == dy:
                j += 1
            else:
                break
        ex, ey = path[j][0] * STEP, path[j][1] * STEP
        sx_m, sy_m = ax * STEP, ay * STEP
        if i == 0:
            sx_m, sy_m = x1, y1
        if j == len(path) - 1:
            ex, ey = x2, y2
        segs.append((al + 1, sx_m, sy_m, ex, ey))
        i = j

    # Add to obstacle list so subsequent nets avoid these tracks & vias!
    for lay, ax, ay, bx, by in segs:
        tracks.append((net, lay, ax, ay, bx, by, 5.0))
    for vx, vy in new_vias:
        vias.append((net, vx, vy, 12.0))
    return segs, new_vias

tasks = [
    ("RELAY1_CTRL", "U1.4", "R_OP1.1"),
    ("RELAY2_CTRL", "U1.5", "R_OP2.1"),
    ("PZEM_UART_TX", "U1.10", "R3.1"),
    ("PZEM_UART_RX", "U1.11", "R5.1"),
]

def run_cli(args):
    p = subprocess.run([EXE] + args, capture_output=True, text=True)
    if p.returncode != 0:
        print("CLI ERR:", p.stderr[:200])
    return p.returncode

for net, p1, p2 in tasks:
    res = solve_astar(net, p1, p2)
    if not res:
        print(f"FAILED to solve {net} ({p1} -> {p2})")
        continue
    segs, nvias = res
    print(f"SOLVED {net} ({p1} -> {p2}): {len(segs)} segs, {len(nvias)} vias")
    for vx, vy in nvias:
        run_cli(['pcb', 'via', '--doc', DOC, '--net', net, '--x', f'{vx:.1f}', '--y', f'{vy:.1f}', '--hole', '12', '--diameter', '24'])
    for lay, ax, ay, bx, by in segs:
        run_cli(['pcb', 'track', '--doc', DOC, '--net', net, '--layer', str(lay), '--width', '10',
                 '--x1', f'{ax:.1f}', '--y1', f'{ay:.1f}', '--x2', f'{bx:.1f}', '--y2', f'{by:.1f}'])
print("DONE ALL 4 NETS!")
