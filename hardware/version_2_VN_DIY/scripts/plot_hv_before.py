import zipfile, re, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Plot exact Top Silkscreen + Component BBoxes in the HV zone (X=0..75, Y=0..105)
b = json.load(open(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\pcb_vn_diy_dump.json", encoding="utf-8-sig"))
M = 1.0 / 39.37007874

fig, ax = plt.subplots(figsize=(9, 10), dpi=130)
ax.set_xlim(-2, 76); ax.set_ylim(-2, 107)
ax.set_aspect("equal")
ax.set_title("CURRENT SmartOutlet_v2_VN_DIY — HV Zone BBoxes & Silkscreen (X=0..75mm)")
ax.add_patch(patches.Rectangle((0, 0), 170, 105, fill=False, edgecolor="black", lw=1.5))
ax.axvline(54.0, color="orange", ls="--", lw=1.2, label="HV/SELV X=54mm")

# Parse GTO silkscreen strokes in X=0..75
with zipfile.ZipFile(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\fab\Gerber_SmartOutlet_v2_VN_DIY_2oz.zip") as z:
    gto = z.read("Gerber_TopSilkscreenLayer.GTO").decode("utf-8", "ignore")

cx, cy = 0.0, 0.0
for line in gto.splitlines():
    m = re.match(r'^(?:X(-?\d+))?(?:Y(-?\d+))?D0([12])\*', line)
    if not m:
        continue
    nx = int(m.group(1)) / 1e5 if m.group(1) else cx
    ny = int(m.group(2)) / 1e5 if m.group(2) else cy
    cmd = m.group(3)
    if cmd == '1' and (0 <= cx <= 76 or 0 <= nx <= 76):
        ax.plot([cx, nx], [cy, ny], color="#333333", lw=0.7, alpha=0.85)
    cx, cy = nx, ny

# Overlay component bboxes & pads
colors = {"F1": "red", "J1": "blue", "J2": "blue", "J3": "blue", "J4": "blue", "RV1": "purple", "PS1": "green", "K1": "teal", "K2": "teal", "K3": "teal"}
for c in b["components"]:
    des = c["designator"]
    bb = c["bbox"]
    x0, y0, x1, y1 = bb["minX"]*M, bb["minY"]*M, bb["maxX"]*M, bb["maxY"]*M
    if x0 > 75:
        continue
    col = colors.get(des, "gray")
    ax.add_patch(patches.Rectangle((x0, y0), x1-x0, y1-y0, fill=True, facecolor=col, alpha=0.14, edgecolor=col, lw=1.2))
    ax.text((x0+x1)/2, (y0+y1)/2, f"{des}\n({c['x']*M:.1f},{c['y']*M:.1f})", ha="center", va="center", fontsize=7, color=col, fontweight="bold")
    for p in c["pads"]:
        ax.plot(p["x"]*M, p["y"]*M, "o", color="darkorange", ms=3)

# M3 holes
for hx, hy in [(5.5, 5.5), (5.5, 99.5)]:
    ax.add_patch(patches.Circle((hx, hy), 3.25, fill=False, edgecolor="red", ls=":", lw=1.2))

ax.grid(True, alpha=0.25)
out = r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\hv_before_audit.png"
plt.tight_layout()
plt.savefig(out, dpi=130)
print("Saved:", out)
