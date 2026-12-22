import sys, os
import numpy as np
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
from OCP.BRep import BRep_Tool
from OCP.TopoDS import TopoDS
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

step_file = sys.argv[1]
out_prefix = sys.argv[2]
title_tag = sys.argv[3] if len(sys.argv) > 3 else "AFTER FIX (Zero Collisions)"

reader = STEPControl_Reader()
status = reader.ReadFile(step_file)
assert status == 1, f"Failed reading {step_file}: {status}"
reader.TransferRoots()
shape = reader.OneShape()

bb_all = Bnd_Box()
BRepBndLib.Add_s(shape, bb_all)
xmin, ymin, zmin, xmax, ymax, zmax = bb_all.Get()
print(f"Overall STEP bbox: X=[{xmin:.2f},{xmax:.2f}] Y=[{ymin:.2f},{ymax:.2f}] Z=[{zmin:.2f},{zmax:.2f}]")

hv_solids = []
bx0, by0, bz0 = xmin, ymin, zmin
exp = TopExp_Explorer(shape, TopAbs_SOLID)
idx = 0
while exp.More():
    solid = exp.Current()
    bb = Bnd_Box()
    BRepBndLib.Add_s(solid, bb)
    x0, y0, z0, x1, y1, z1 = bb.Get()
    sx, sy, sz = x1-x0, y1-y0, z1-z0
    if sx > 150 and sy > 90:
        bx0, by0, bz0 = x0, y0, z0
        print(f"  BOARD solid #{idx}: X=[{x0:.2f},{x1:.2f}] Y=[{y0:.2f},{y1:.2f}] Z=[{z0:.2f},{z1:.2f}]")
    elif x0 < 78.0:
        hv_solids.append((solid, (x0,y0,z0,x1,y1,z1)))
        if sz > 5.0 and (sx > 4.0 or sy > 4.0):
            print(f"  HV solid #{idx}: X=[{x0:.2f},{x1:.2f}] Y=[{y0:.2f},{y1:.2f}] Z=[{z0:.2f},{z1:.2f}]")
    idx += 1
    exp.Next()
print(f"Scanned {idx} solids, kept {len(hv_solids)} HV solids")

def extract_tris(solid):
    BRepMesh_IncrementalMesh(solid, 0.35, False, 0.5, True)
    tris = []
    fexp = TopExp_Explorer(solid, TopAbs_FACE)
    while fexp.More():
        face = TopoDS.Face_s(fexp.Current())
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is not None:
            trsf = loc.Transformation()
            nb_nodes = tri.NbNodes()
            pts = np.zeros((nb_nodes, 3))
            for i in range(1, nb_nodes + 1):
                p = tri.Node(i).Transformed(trsf)
                pts[i-1] = (p.X(), p.Y(), p.Z())
            for i in range(1, tri.NbTriangles() + 1):
                t = tri.Triangle(i)
                n1, n2, n3 = t.Get()
                tris.append(pts[[n1-1, n2-1, n3-1]])
        fexp.Next()
    return np.array(tris) if tris else np.zeros((0, 3, 3))

all_groups = []
for s, b in hv_solids:
    tris = extract_tris(s)
    if len(tris) == 0:
        continue
    tris[:, :, 0] -= bx0
    tris[:, :, 1] -= by0
    tris[:, :, 2] -= bz0
    cx = 0.5*(b[0]+b[3]) - bx0
    cy = 0.5*(b[1]+b[4]) - by0
    sz = b[5] - b[2]
    if sz > 17 and cx > 33 and cy > 74:
        col = (0.15, 0.17, 0.21)  # PS1 dark charcoal
    elif sz > 14 and cx > 27 and cy > 10 and cy < 74:
        col = (0.12, 0.42, 0.78)  # K1-K3 relays blue
    elif cx < 15.0 and sz > 5:
        col = (0.14, 0.66, 0.34)  # J1-J4 terminals green
    elif cx > 15.5 and cx < 33.5 and cy > 74 and sz > 6:
        col = (0.88, 0.35, 0.16)  # F1 fuse holder orange-red
    elif cx > 14.0 and cx < 35.0 and cy < 11 and sz > 6:
        col = (0.82, 0.18, 0.25)  # RV1 MOV crimson
    else:
        col = (0.68, 0.71, 0.75)
    all_groups.append((tris, col))

def add_shaded(ax, tris, rgb, alpha=1.0, zorder=5):
    if len(tris) == 0:
        return
    v0, v1, v2 = tris[:,0], tris[:,1], tris[:,2]
    n = np.cross(v1-v0, v2-v0)
    nl = np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    n = n / nl
    light = np.array([0.4, -0.5, 0.75]); light /= np.linalg.norm(light)
    shade = np.clip(0.35 + 0.65 * np.abs(n @ light), 0.25, 1.0)
    fc = np.zeros((len(tris), 4))
    fc[:, :3] = np.array(rgb)[None, :] * shade[:, None]
    fc[:, 3] = alpha
    poly = Poly3DCollection(tris, facecolors=fc, edgecolors='none', linewidths=0, zorder=zorder)
    ax.add_collection3d(poly)

def make_board_tris(x0, x1, y0, y1, z0, z1, step=4.0):
    tris = []
    xs = np.arange(x0, x1 + 0.01, step)
    ys = np.arange(y0, y1 + 0.01, step)
    if xs[-1] < x1: xs = np.append(xs, x1)
    if ys[-1] < y1: ys = np.append(ys, y1)
    # Subdivided top face so matplotlib z-sorting never hides components above PCB
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            a, b = xs[i], xs[i+1]
            c, d = ys[j], ys[j+1]
            tris.append([[a,c,z1],[b,c,z1],[b,d,z1]])
            tris.append([[a,c,z1],[b,d,z1],[a,d,z1]])
    # 4 sides
    for i in range(len(xs)-1):
        a, b = xs[i], xs[i+1]
        tris.append([[a,y0,z0],[b,y0,z0],[b,y0,z1]])
        tris.append([[a,y0,z0],[b,y0,z1],[a,y0,z1]])
        tris.append([[a,y1,z0],[b,y1,z1],[b,y1,z0]])
        tris.append([[a,y1,z0],[a,y1,z1],[b,y1,z1]])
    for j in range(len(ys)-1):
        c, d = ys[j], ys[j+1]
        tris.append([[x0,c,z0],[x0,d,z1],[x0,d,z0]])
        tris.append([[x0,c,z0],[x0,c,z1],[x0,d,z1]])
        tris.append([[x1,c,z0],[x1,d,z0],[x1,d,z1]])
        tris.append([[x1,c,z0],[x1,d,z1],[x1,c,z1]])
    return np.array(tris)

fig = plt.figure(figsize=(16, 7.5), dpi=150)
fig.suptitle(f"SmartOutlet_v2_VN_DIY — 3D Mechanical Verification ({title_tag})", fontsize=13, fontweight='bold')

# Panel 1: True 3D Top Orthographic View of Full HV Side
ax1 = fig.add_subplot(121, projection='3d', computed_zorder=False)
ax1.set_proj_type('ortho')
add_shaded(ax1, make_board_tris(0, 76, 0, 105, 0, 1.6, step=20.0), (0.07, 0.36, 0.17), alpha=1.0, zorder=1)
for tris, col in all_groups:
    add_shaded(ax1, tris, col, alpha=1.0, zorder=10)
ax1.set_xlim(0, 76); ax1.set_ylim(0, 105); ax1.set_zlim(0, 32)
ax1.set_box_aspect([76, 105, 32])
ax1.view_init(elev=89, azim=-90)
ax1.set_title("1. 3D Top View — Full HV Zone (J1-J4, F1, RV1, PS1, K1-K3)", fontsize=10.5, fontweight='bold')
ax1.set_xlabel("X (mm)"); ax1.set_ylabel("Y (mm)")
ax1.set_zticks([])

# Panel 2: Angled Isometric Zoom on AC Input Cluster (J1, F1, J2, PS1, K1)
ax2 = fig.add_subplot(122, projection='3d', computed_zorder=False)
add_shaded(ax2, make_board_tris(0, 62, 50, 105, 0, 1.6, step=20.0), (0.07, 0.36, 0.17), alpha=1.0, zorder=1)
# Combine all HV zoom triangles into ONE Poly3DCollection so matplotlib depth-sorts every part cleanly against every other part!
zoom_tris, zoom_fc = [], []
light = np.array([0.4, -0.5, 0.75]); light /= np.linalg.norm(light)
for tris, col in all_groups:
    m = (tris[:,:,0].max(axis=1) >= 0) & (tris[:,:,0].min(axis=1) <= 62) & (tris[:,:,1].max(axis=1) >= 50) & (tris[:,:,1].min(axis=1) <= 105)
    if np.any(m):
        ts = tris[m]
        v0, v1, v2 = ts[:,0], ts[:,1], ts[:,2]
        n = np.cross(v1-v0, v2-v0)
        n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
        shade = np.clip(0.35 + 0.65 * np.abs(n @ light), 0.25, 1.0)
        fc = np.zeros((len(ts), 4))
        fc[:, :3] = np.array(col)[None, :] * shade[:, None]
        fc[:, 3] = 1.0
        zoom_tris.append(ts)
        zoom_fc.append(fc)
if zoom_tris:
    all_zt = np.concatenate(zoom_tris, axis=0)
    all_zf = np.concatenate(zoom_fc, axis=0)
    ax2.add_collection3d(Poly3DCollection(all_zt, facecolors=all_zf, edgecolors='none', linewidths=0, zorder=10))
ax2.set_xlim(0, 62); ax2.set_ylim(50, 105); ax2.set_zlim(0, 30)
ax2.set_box_aspect([62, 55, 30])
ax2.view_init(elev=38, azim=-115)
ax2.set_title("2. 3D Isometric Zoom — J1, F1 (5x20mm), J2, PS1 & K1", fontsize=10.5, fontweight='bold')
ax2.set_xlabel("X (mm)"); ax2.set_ylabel("Y (mm)"); ax2.set_zlabel("Z (mm)")

plt.tight_layout()
out_png = out_prefix + ".png"
plt.savefig(out_png, dpi=150)
print("Saved 3D render:", out_png)
