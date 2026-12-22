import numpy as np
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi')

# 1. Sample exact temperatures at key components (note KiPI y = -EasyEDA_y_mm!)
selv = np.load(OUT / 'selv_thermal_25c.npz')
hv = np.load(OUT / 'hv_thermal_k3_2oz.npz')

def sample_t(npz, x_mm, y_mm_easyeda):
    xs, ys, temps = npz['x'], npz['y'], npz['temps']
    tmax_map = np.nanmax(temps, axis=0)
    ix = int(np.argmin(np.abs(xs - x_mm)))
    iy = int(np.argmin(np.abs(ys - (-y_mm_easyeda))))
    # local 3x3 max around component center
    patch = tmax_map[max(0,iy-1):iy+2, max(0,ix-1):ix+2]
    return float(np.nanmax(patch))

print("=== KEY COMPONENT PCB TEMPERATURES (25 C ambient, 2 oz copper) ===")
selv_pts = [
    ("U3 (AMS1117-3.3, 0.56W LDO)", 88.5, 92.0),
    ("U1 (ESP32-S3-WROOM-1, 0.82W)", 121.0, 88.0),
    ("U9 (CH340C)", 136.0, 32.5),
    ("PS1 (HLK-5M05 sec)", 69.0, 82.0),
    ("K1.5 coil pad (concentrated 0.38W)", 46.3, 58.0),
    ("K2.5 coil pad", 46.3, 36.0),
    ("K3.5 coil pad", 46.3, 14.0),
    ("J_EXP_3V3", 159.1, 45.0),
]
selv_sampled = {}
for name, x, y in selv_pts:
    t = sample_t(selv, x, y)
    selv_sampled[name] = round(t, 2)
    print(f"  SELV | {name:38s}: {t:6.2f} C  (dT = +{t-25.0:5.2f} C)")

hv_pts = [
    ("J1.1/F1.1 (HV_L_IN 10A)", 15.0, 80.4),
    ("HV_N Spine (10A @ X=16mm)", 16.0, 50.0),
    ("HV_L_FUSED Spine (10A @ X=27.5mm)", 27.5, 50.0),
    ("K3.1 COM -> K3.3 NO (10A)", 40.0, 20.0),
    ("J4 (CH3 Output 10A)", 9.0, 20.0),
    ("SELV Boundary (X=60mm)", 60.0, 50.0),
]
hv_sampled = {}
for name, x, y in hv_pts:
    t = sample_t(hv, x, y)
    hv_sampled[name] = round(t, 2)
    print(f"  HV   | {name:38s}: {t:6.2f} C  (dT = +{t-25.0:5.2f} C)")

# 2. Plot side-by-side 2D Thermal Heatmaps
fig, axes = plt.subplots(1, 2, figsize=(16, 6.2), dpi=150)
fig.patch.set_facecolor('#0d1117')

for ax, npz, title, marks in [
    (axes[0], selv, 'KiPI Electro-Thermal: SELV Full Load (573mA @ +5V, 315mA @ +3V3, 2oz, Ta=25°C)', [
        ('U3 AMS1117', 88.5, 92.0), ('U1 ESP32-S3', 121.0, 88.0), ('U9 CH340C', 136.0, 32.5), ('K1.5*', 46.3, 58.0)
    ]),
    (axes[1], hv, 'KiPI Electro-Thermal: AC 220V 10A Continuous on Farthest CH3 (K3/J4, 2oz, Ta=25°C)', [
        ('Peak J1-F1', 15.0, 80.4), ('HV_N 10A', 16.0, 48.0), ('HV_L 10A', 27.5, 48.0), ('K3->J4', 25.0, 20.0)
    ]),
]:
    xs, ys = npz['x'], -npz['y']  # convert KiCad Y-down back to EasyEDA Y-up (0..105 mm)!
    tmap = np.nanmax(npz['temps'], axis=0)
    # Sort Y ascending for imshow
    order = np.argsort(ys)
    ys_s = ys[order]
    tmap_s = tmap[order, :]
    im = ax.imshow(tmap_s, origin='lower', extent=[xs[0], xs[-1], ys_s[0], ys_s[-1]],
                   cmap='inferno', vmin=25.0, vmax=max(78.0, float(np.nanmax(tmap_s))), aspect='equal')
    ax.axvline(59.44, color='#38bdf8', linestyle='--', linewidth=1.2, alpha=0.8)
    ax.text(60.5, 4.0, 'HV | SELV', color='#38bdf8', fontsize=8, fontweight='bold')
    for lbl, mx, my in marks:
        tval = sample_t(npz, mx, my)
        ax.plot(mx, my, 'wo', markersize=4, markeredgecolor='black')
        ax.annotate(f"{lbl}\n{tval:.1f}°C", (mx, my), xytext=(mx+4, min(97, my+4)),
                    color='white', fontsize=8, fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.2', fc='#111827', ec='#94a3b8', alpha=0.85),
                    arrowprops=dict(arrowstyle='->', color='white', lw=0.8))
    ax.set_title(title, color='white', fontsize=10, fontweight='bold', pad=8)
    ax.set_xlabel('X (mm)', color='#cbd5e1'); ax.set_ylabel('Y (mm)', color='#cbd5e1')
    ax.set_facecolor('#111827'); ax.tick_params(colors='#94a3b8')
    cb = fig.colorbar(im, ax=ax, fraction=0.036, pad=0.02)
    cb.set_label('PCB Copper Temperature (°C)', color='#cbd5e1')
    cb.ax.yaxis.set_tick_params(color='#94a3b8')
    plt.setp(plt.getp(cb.ax.axes, 'yticklabels'), color='#cbd5e1')

plt.tight_layout()
plt.savefig(OUT / 'kipi_thermal_maps.png', dpi=150, facecolor=fig.get_facecolor())
plt.close(fig)
print("Saved kipi/kipi_thermal_maps.png")

# 3. Plot AC PDN Impedance Bode Curves (+3V3 & +5V)
ac3 = np.load(OUT / 'ac_pdn_3v3.npz')
ac5 = np.load(OUT / 'ac_pdn_5v.npz')

fig, axes = plt.subplots(1, 2, figsize=(15, 5.6), dpi=150)
fig.patch.set_facecolor('#0d1117')

ax = axes[0]
ax.set_facecolor('#111827')
f3 = ac3['freqs']
ax.loglog(f3, ac3['U1_ESP32S3_3V3'], color='#38bdf8', lw=2.2, label='U1 ESP32-S3 (+3V3) — Droop 10.9 mV @ 250mA step')
ax.loglog(f3, ac3['U9_CH340C_3V3'], color='#a78bfa', lw=1.8, linestyle='--', label='U9 CH340C (+3V3) — Droop 3.9 mV @ 50mA step')
ax.loglog([1e5, 1e7], [0.60, 0.60], color='#f59e0b', lw=1.8, linestyle=':', label='Board-level PDN target 0.60 Ω (100kHz–10MHz)')
ax.axvspan(1e5, 1e7, color='#22c55e', alpha=0.08)
ax.set_title('KiPI AC PDN Impedance — +3V3 Rail (6× 1206 Caps, DC-Bias + Thermal Derated)', color='white', fontsize=10, fontweight='bold')
ax.set_xlabel('Frequency (Hz)', color='#cbd5e1'); ax.set_ylabel('|Z| (Ω)', color='#cbd5e1')
ax.grid(True, which='both', color='#334155', alpha=0.45)
ax.tick_params(colors='#94a3b8')
ax.legend(facecolor='#1e293b', edgecolor='#475569', labelcolor='white', fontsize=8)

ax = axes[1]
ax.set_facecolor('#111827')
f5 = ac5['freqs']
ax.loglog(f5, ac5['U3_Input_5V'], color='#fb923c', lw=2.2, label='U3 AMS1117 Input (+5V) — Droop 77.5 mV @ 250mA step')
ax.loglog(f5, ac5['K1_Coil_5V'], color='#f43f5e', lw=1.8, linestyle='--', label='K1 Relay Coil (+5V) — Droop 23.8 mV @ 80mA step')
ax.loglog([5e4, 5e6], [0.50, 0.50], color='#f59e0b', lw=1.8, linestyle=':', label='Reference 0.50 Ω (50kHz–5MHz)')
ax.set_title('KiPI AC PDN Impedance — +5V Rail (C1 100nF + C2 10µF, DC-Bias + Thermal Derated)', color='white', fontsize=10, fontweight='bold')
ax.set_xlabel('Frequency (Hz)', color='#cbd5e1'); ax.set_ylabel('|Z| (Ω)', color='#cbd5e1')
ax.grid(True, which='both', color='#334155', alpha=0.45)
ax.tick_params(colors='#94a3b8')
ax.legend(facecolor='#1e293b', edgecolor='#475569', labelcolor='white', fontsize=8)

plt.tight_layout()
plt.savefig(OUT / 'kipi_ac_pdn_bode.png', dpi=150, facecolor=fig.get_facecolor())
plt.close(fig)
print("Saved kipi/kipi_ac_pdn_bode.png")
