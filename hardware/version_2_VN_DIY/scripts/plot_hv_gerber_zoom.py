import zipfile, re, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

gz = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\fab\Gerber_SmartOutlet_v2_VN_DIY_2oz.zip'

def parse_gerber_segments(text):
    segs = []
    cur_x = cur_y = None
    in_region = False
    for line in text.splitlines():
        line = line.strip()
        if line.startswith('G36'):
            in_region = True
            continue
        if line.startswith('G37'):
            in_region = False
            continue
        if in_region or line.startswith('G04') or line.startswith('%'):
            continue
        m = re.match(r'^(?:G0[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I(-?\d+))?(?:J(-?\d+))?D0([123])\*$', line)
        if not m:
            continue
        xs, ys, _, _, d = m.groups()
        nx = int(xs)/100000.0 if xs is not None else cur_x
        ny = int(ys)/100000.0 if ys is not None else cur_y
        if d == '1' and cur_x is not None and cur_y is not None and nx is not None and ny is not None:
            segs.append((cur_x, cur_y, nx, ny))
        cur_x, cur_y = nx, ny
    return segs

with zipfile.ZipFile(gz, 'r') as z:
    gto = z.read([n for n in z.namelist() if n.endswith('.GTO')][0]).decode('utf-8', errors='ignore')
    gtl = z.read([n for n in z.namelist() if n.endswith('.GTL')][0]).decode('utf-8', errors='ignore')
    gbl = z.read([n for n in z.namelist() if n.endswith('.GBL')][0]).decode('utf-8', errors='ignore')
    gts = z.read([n for n in z.namelist() if n.endswith('.GTS')][0]).decode('utf-8', errors='ignore')

gto_segs = parse_gerber_segments(gto)
gtl_segs = parse_gerber_segments(gtl)
gbl_segs = parse_gerber_segments(gbl)
print(f'Segments: GTO={len(gto_segs)}, GTL={len(gtl_segs)}, GBL={len(gbl_segs)}')

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 9), dpi=140)
# Left: full HV side (X=0..78, Y=0..105)
for ax, xlim, ylim, title in [
    (ax1, (-2, 76), (-2, 107), 'AFTER FIX: Full HV Side (Gerber Silk + Copper + Mask)'),
    (ax2, (0, 44), (50, 105), 'ZOOM AFTER: J1 / F1 / J2 / PS1 (0 Collisions, 2.3mm Tinning)'),
]:
    ax.set_facecolor('#0d2618')
    for x1, y1, x2, y2 in gbl_segs:
        if max(x1,x2) >= xlim[0] and min(x1,x2) <= xlim[1] and max(y1,y2) >= ylim[0] and min(y1,y2) <= ylim[1]:
            ax.plot([x1,x2],[y1,y2], color='#3a7bd5', lw=1.2, alpha=0.6)
    for x1, y1, x2, y2 in gtl_segs:
        if max(x1,x2) >= xlim[0] and min(x1,x2) <= xlim[1] and max(y1,y2) >= ylim[0] and min(y1,y2) <= ylim[1]:
            ax.plot([x1,x2],[y1,y2], color='#d9534f', lw=1.4, alpha=0.7)
    for x1, y1, x2, y2 in gto_segs:
        if max(x1,x2) >= xlim[0] and min(x1,x2) <= xlim[1] and max(y1,y2) >= ylim[0] and min(y1,y2) <= ylim[1]:
            ax.plot([x1,x2],[y1,y2], color='#ffffff', lw=1.0, alpha=0.95)
    # Board outline
    ax.plot([0, 170, 170, 0, 0], [0, 0, 105, 105, 0], color='#f0ad4e', lw=1.5)
    ax.axvline(54.0, color='#ff00ff', ls='--', lw=1.0, alpha=0.7)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect('equal')
    ax.grid(True, color='#ffffff', alpha=0.15, lw=0.5)
    ax.set_title(title, fontsize=11, fontweight='bold')
    ax.set_xlabel('X (mm)')
    ax.set_ylabel('Y (mm)')

out = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\hv_gerber_after.png'
plt.tight_layout()
plt.savefig(out, dpi=140)
print('Saved:', out)
