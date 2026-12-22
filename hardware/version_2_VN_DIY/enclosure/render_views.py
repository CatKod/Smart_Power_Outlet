import os
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from build123d import *

OUT_DIR = r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\enclosure"

# Load exported STLs + generate quick PCB ref STL in temp for rendering
import sys
sys.path.insert(0, OUT_DIR)
import build_enclosure as be

tmp_dir = os.path.join(OUT_DIR, "_tmp")
os.makedirs(tmp_dir, exist_ok=True)
lid_asm_stl = os.path.join(tmp_dir, "lid_asm.stl")
pcb_stl = os.path.join(tmp_dir, "pcb_ref.stl")
export_stl(be.lid_part, lid_asm_stl, tolerance=0.1)
export_stl(be.pcb_ref, pcb_stl, tolerance=0.1)

m_base = trimesh.load(os.path.join(OUT_DIR, "SmartOutlet_v2_VN_DIY_Base.stl"))
m_lid  = trimesh.load(lid_asm_stl)
m_pcb  = trimesh.load(pcb_stl)

def plot_mesh(ax, mesh, color, alpha=1.0, z_shift=0.0):
    verts = mesh.vertices.copy()
    verts[:, 2] += z_shift
    faces = mesh.faces
    tris = verts[faces]
    # Simple directional shading
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    n = np.cross(v1 - v0, v2 - v0)
    nl = np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    n = n / nl
    light = np.array([0.45, -0.55, 0.70])
    light /= np.linalg.norm(light)
    shade = np.clip(0.35 + 0.65 * np.abs(n @ light), 0.25, 1.0)
    base_rgb = np.array(color[:3])
    fcols = np.zeros((len(tris), 4))
    fcols[:, :3] = base_rgb[None, :] * shade[:, None]
    fcols[:, 3] = alpha
    poly = Poly3DCollection(tris, facecolors=fcols, edgecolors="none", linewidths=0)
    ax.add_collection3d(poly)

def set_axes_equal(ax, xlim, ylim, zlim):
    ax.set_xlim(xlim); ax.set_ylim(ylim); ax.set_zlim(zlim)
    ax.set_box_aspect([xlim[1]-xlim[0], ylim[1]-ylim[0], zlim[1]-zlim[0]])
    ax.set_xlabel("X (mm)", fontsize=8)
    ax.set_ylabel("Y (mm)", fontsize=8)
    ax.set_zlabel("Z (mm)", fontsize=8)
    ax.tick_params(labelsize=7)

fig = plt.figure(figsize=(14, 10), dpi=150)
fig.suptitle("SmartOutlet_v2_VN_DIY — Parametric 3D Enclosure (PETG/ASA/PC-ABS)", fontsize=13, fontweight="bold")

# 1. Exploded Isometric View (Base + PCB + Lid)
ax1 = fig.add_subplot(221, projection="3d")
plot_mesh(ax1, m_base, (0.22, 0.26, 0.31), alpha=1.0, z_shift=0.0)
plot_mesh(ax1, m_pcb,  (0.10, 0.55, 0.26), alpha=0.95, z_shift=16.0)
plot_mesh(ax1, m_lid,  (0.75, 0.79, 0.84), alpha=0.90, z_shift=36.0)
set_axes_equal(ax1, (-15, 185), (-10, 118), (0, 82))
ax1.view_init(elev=26, azim=-55)
ax1.set_title("1. Exploded Assembly (Base + PCB + Lid)", fontsize=10)

# 2. Assembled Iso View (Left AC J1-J4 + Front CN1B/TC1)
ax2 = fig.add_subplot(222, projection="3d")
plot_mesh(ax2, m_base, (0.22, 0.26, 0.31), alpha=1.0)
plot_mesh(ax2, m_lid,  (0.75, 0.79, 0.84), alpha=0.88)
set_axes_equal(ax2, (-15, 185), (-10, 118), (0, 45))
ax2.view_init(elev=24, azim=-125)
ax2.set_title("2. Assembled — AC Left (J1-J4) & Front (CN1B / USB-C)", fontsize=10)

# 3. Base Interior Top-Down View (PCB seated inside Base)
ax3 = fig.add_subplot(223, projection="3d")
plot_mesh(ax3, m_base, (0.22, 0.26, 0.31), alpha=1.0)
plot_mesh(ax3, m_pcb,  (0.10, 0.55, 0.26), alpha=0.95)
set_axes_equal(ax3, (-15, 185), (-10, 118), (0, 40))
ax3.view_init(elev=52, azim=-75)
ax3.set_title("3. Base + PCB Seating (4x M3 Standoffs, HV Rib X=54mm)", fontsize=10)

# 4. Exact 2D Cross-Section Cuts (XZ @ Y=42mm through K2/J3/Rib AND XZ @ Y=89mm through PS1/F1/U1)
ax4 = fig.add_subplot(224)
for y_cut, col, lbl, offset in [(42.0, "#1f77b4", "Cut Y=42mm (J3, K2, HV Rib X=54mm)", 0.0),
                                 (89.0, "#d62728", "Cut Y=89mm (J1, F1, PS1 H=23mm, U1)", 48.0)]:
    for m, mc, lw in [(m_base, "#2b333d", 1.8), (m_lid, "#5a7d9a", 1.6), (m_pcb, "#1a8a44", 1.5)]:
        sec = m.section(plane_origin=[0, y_cut, 0], plane_normal=[0, 1, 0])
        if sec is None:
            continue
        for ent in sec.entities:
            pts = sec.vertices[ent.points]
            ax4.plot(pts[:, 0], pts[:, 2] + offset, color=mc, linewidth=lw)
    ax4.text(-10, offset + 42.5, lbl, fontsize=8.5, fontweight="bold", color=col)

ax4.axvline(54.0, color="#ff7f0e", linestyle="--", linewidth=1.0, label="HV/SELV Rib (X=54mm)")
ax4.set_xlim(-14, 184)
ax4.set_ylim(-2, 96)
ax4.set_aspect("equal", adjustable="box")
ax4.set_xlabel("X (mm)", fontsize=8)
ax4.set_ylabel("Z (mm) [Upper cut shifted +48mm]", fontsize=8)
ax4.set_title("4. True B-Rep Cross-Sections (XZ @ Y=42mm & Y=89mm)", fontsize=10)
ax4.grid(True, alpha=0.3)
ax4.legend(loc="lower right", fontsize=7.5)

plt.tight_layout()
out_png = os.path.join(OUT_DIR, "SmartOutlet_v2_VN_DIY_Enclosure_Views.png")
plt.savefig(out_png, dpi=150)
print("Rendered:", out_png)
