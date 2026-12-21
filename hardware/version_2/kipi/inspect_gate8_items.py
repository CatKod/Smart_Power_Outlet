import numpy as np, json, math
from pathlib import Path
from scipy.sparse.csgraph import connected_components
from scipy.sparse import csr_matrix
from kipi.sources.easyeda_pro.source import EasyedaProSource
from kipi.dc.pi.model import PISetup, Vrm, Load, PinRef
from kipi.dc.solver.setup import SolveSettings
from kipi.dc.pi.tree import solve_tree

snap = EasyedaProSource(Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\source\SmartOutlet_v2_gate6.epro2')).load()
for c in snap.stackup.copper: c.thickness_mm = 0.070

setup = PISetup(
    vrms=[Vrm(name="PS1_5V", output=PinRef("PS1","+5V",["4"]), ground=PinRef("PS1","GND",["3"]), voltage=5.0, kind="source")],
    loads=[Load(name="K1", supply=PinRef("K1","+5V",["5"]), ground=PinRef("Q1","GND",["2"]), current=0.1)],
    settings=SolveSettings(max_edge_mm=1.0),
)
tree = solve_tree(snap, setup)
g = tree.groups["GND"].result
mesh = g.mesh
nv = g.solution.node_v
nan_idx = np.where(~np.isfinite(nv))[0]
print(f"Total GND mesh nodes: {len(nv)} | Disconnected (NaN) nodes: {len(nan_idx)}")

# Cluster the NaN nodes using triangle edges
nan_set = set(nan_idx.tolist())
idx_map = {orig: k for k, orig in enumerate(nan_idx)}
rows, cols = [], []
for ti, (a, b_i, c) in enumerate(mesh.tris):
    if a in nan_set and b_i in nan_set and c in nan_set:
        ia, ib, ic = idx_map[a], idx_map[b_i], idx_map[c]
        rows.extend([ia,ib,ic]); cols.extend([ib,ic,ia])
adj = csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(nan_idx), len(nan_idx)))
adj = adj + adj.T
n_isl, lbl = connected_components(adj, directed=False)
print(f"Found {n_isl} disconnected GND copper island(s):")
for cid in range(n_isl):
    sub = nan_idx[lbl == cid]
    pts = mesh.points[sub]
    x0, x1 = pts[:,0].min(), pts[:,0].max()
    y0, y1 = (-pts[:,1]).min(), (-pts[:,1]).max()
    t_mask = np.isin(mesh.tris[:,0], sub)
    lays = sorted(set(mesh.tri_layer[t_mask].tolist())) if t_mask.any() else []
    lstr = ','.join('Top(L1)' if l==3 else ('Bot(L2)' if l==34 else str(l)) for l in lays)
    cx, cy = (x0+x1)/2, (y0+y1)/2
    print(f"  Island #{cid+1}: nodes={len(sub):3d} | layer={lstr:8s} | X={x0:6.2f}..{x1:6.2f} mm, Y={y0:6.2f}..{y1:6.2f} mm (size {x1-x0:.2f}x{y1-y0:.2f} mm) center=({cx:.2f},{cy:.2f}) mm = ({cx*39.37:.0f},{cy*39.37:.0f}) mil")

# Check J1.1 -> F1.1 ($2N38) clearances for Solder Mask tinning evaluation
b = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_gate6_final.json', encoding='utf-8'))
M = 1.0 / 39.37007874
hv_l_in = [t for t in b['copper']['lines'] if t.get('net') == '$2N38']
print("\n=== J1.1 -> F1.1 ($2N38) SOLDER MASK TINNING CLEARANCE AUDIT ===")
for t in hv_l_in:
    print(f"  Track L{t['layer']} w={t['lineWidth']*M:.2f}mm: ({t['startX']*M:.2f},{t['startY']*M:.2f}) -> ({t['endX']*M:.2f},{t['endY']*M:.2f})")

def pt_seg(px,py,ax,ay,bx,by):
    dx,dy = bx-ax, by-ay
    if dx==0 and dy==0: return math.hypot(px-ax, py-ay)
    u = max(0.0, min(1.0, ((px-ax)*dx + (py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+u*dx), py-(ay+u*dy))

neighbors = []
for c in b['components']:
    for p in c['pads']:
        if p.get('net') == '$2N38' or p.get('layer') not in (1, 12): continue
        pr = max(p.get('width',30), p.get('height',30)) * M / 2.0
        md = min(pt_seg(p['x']*M, p['y']*M, t['startX']*M, t['startY']*M, t['endX']*M, t['endY']*M) - pr - t['lineWidth']*M/2.0 for t in hv_l_in)
        if md < 12.0:
            neighbors.append((md, f"PAD {c['designator']}.{p.get('padNumber')}({p.get('net')}) at ({p['x']*M:.1f},{p['y']*M:.1f})"))

for ot in b['copper']['lines']:
    if ot.get('net') == '$2N38' or ot['layer'] != 1: continue
    md = min(min(
        pt_seg(ot['startX']*M, ot['startY']*M, t['startX']*M, t['startY']*M, t['endX']*M, t['endY']*M),
        pt_seg(ot['endX']*M, ot['endY']*M, t['startX']*M, t['startY']*M, t['endX']*M, t['endY']*M),
        pt_seg(t['startX']*M, t['startY']*M, ot['startX']*M, ot['startY']*M, ot['endX']*M, ot['endY']*M),
        pt_seg(t['endX']*M, t['endY']*M, ot['startX']*M, ot['startY']*M, ot['endX']*M, ot['endY']*M),
    ) - (t['lineWidth'] + ot['lineWidth']) * M / 2.0 for t in hv_l_in)
    if md < 12.0:
        neighbors.append((md, f"L1 TRACK ({ot.get('net')}) ({ot['startX']*M:.1f},{ot['startY']*M:.1f})->({ot['endX']*M:.1f},{ot['endY']*M:.1f})"))

for d, desc in sorted(neighbors)[:8]:
    print(f"  Edge-to-edge clearance = {d:.2f} mm  |  {desc}")
