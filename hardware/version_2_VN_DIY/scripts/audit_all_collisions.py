import json, math
from pathlib import Path

dump_path = Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\pcb_vn_diy_dump.json")
raw = dump_path.read_text(encoding="utf-8-sig", errors="replace")
d = json.loads(raw[raw.find('{'):raw.rfind('}')+1])
b = d.get("result", d)
comps = b.get("components", [])
M = 1.0 / 39.37007874

print(f"Total components in live PCB dump: {len(comps)}")
boxes = []
for c in comps:
    des = c.get("designator", "?")
    bb = c.get("bbox") or {}
    x0 = bb.get("minX", 0) * M
    y0 = bb.get("minY", 0) * M
    x1 = bb.get("maxX", 0) * M
    y1 = bb.get("maxY", 0) * M
    cx = c.get("x", 0) * M
    cy = c.get("y", 0) * M
    rot = c.get("rotation", 0)
    fp = c.get("footprintName") or c.get("footprint") or ""
    boxes.append((des, x0, y0, x1, y1, cx, cy, rot, fp))

# Print HV + swapped components exact bboxes
watch = {'J1','J2','J3','J4','F1','RV1','PS1','K1','K2','K3','U2','U4','U5','Q1','Q2','Q3','Q9','Q10','Q_LV1','Q_LV2','CN1B','TC1','U1','D1','D2','D3','U9'}
print("\n=== KEY COMPONENT EXACT BBOXES (mm) ===")
for des, x0, y0, x1, y1, cx, cy, rot, fp in sorted(boxes, key=lambda z: z[0]):
    if des in watch:
        print(f"  {des:6s} @({cx:6.2f},{cy:6.2f}) r={rot:3} | X=[{x0:6.2f}..{x1:6.2f}] Y=[{y0:6.2f}..{y1:6.2f}] size={x1-x0:5.2f}x{y1-y0:5.2f} | {fp}")

# Full pairwise collision / tight gap audit across ALL 77 components
overlaps = []
tight = []
for i in range(len(boxes)):
    d1, ax0, ay0, ax1, ay1, *_ = boxes[i]
    for j in range(i + 1, len(boxes)):
        d2, bx0, by0, bx1, by1, *_ = boxes[j]
        dx = max(bx0 - ax1, ax0 - bx1)
        dy = max(by0 - ay1, ay0 - by1)
        if dx < 0 and dy < 0:
            # Overlap!
            ox = min(ax1, bx1) - max(ax0, bx0)
            oy = min(ay1, by1) - max(ay0, by0)
            overlaps.append((d1, d2, round(ox, 2), round(oy, 2), round(ox * oy, 2)))
        else:
            gap = math.hypot(max(0.0, dx), max(0.0, dy))
            if gap < 0.5:
                tight.append((d1, d2, round(gap, 2)))

print(f"\n=== OVERLAPPING PAIRS ({len(overlaps)}) ===")
for d1, d2, ox, oy, area in sorted(overlaps, key=lambda x: -x[4]):
    print(f"  COLLISION: {d1:10s} <-> {d2:10s} | overlap = {ox:5.2f} x {oy:5.2f} mm (area={area:.1f} mm^2)")

print(f"\n=== TIGHT PAIRS (< 0.50 mm gap) ({len(tight)}) ===")
for d1, d2, g in sorted(tight, key=lambda x: x[2]):
    print(f"  TIGHT:     {d1:10s} <-> {d2:10s} | gap = {g:.2f} mm")

# Check clearance to 4x M3 mounting holes (keepout R = 3.25 mm) and board edges (0..170, 0..105)
m3 = [("H1", 5.5, 5.5), ("H2", 164.5, 5.5), ("H3", 5.5, 99.5), ("H4", 164.5, 99.5)]
print("\n=== M3 MOUNTING HOLE & BOARD EDGE CHECK ===")
for des, x0, y0, x1, y1, cx, cy, rot, fp in sorted(boxes, key=lambda z: z[0]):
    if x0 < 0.0 or x1 > 170.0 or y0 < 0.0 or y1 > 105.0:
        print(f"  EDGE OVERHANG: {des:10s} X=[{x0:.2f}..{x1:.2f}] Y=[{y0:.2f}..{y1:.2f}]")
    for hid, hx, hy in m3:
        # Nearest point on rect to (hx, hy)
        nx = min(max(hx, x0), x1)
        ny = min(max(hy, y0), y1)
        dist = math.hypot(nx - hx, ny - hy)
        if dist < 3.5:
            print(f"  NEAR {hid}: {des:10s} dist to hole center = {dist:.2f} mm (M3 head R=3.0mm)")
