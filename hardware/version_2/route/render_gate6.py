import json, math
from PIL import Image, ImageDraw, ImageFont

b = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_gate6_final.json', encoding='utf-8'))
hv_nets = {'$2N38', 'HV_L_FUSED', '$4N277', '$4N290', '$4N303', 'HV_N', 'PE'}
M = 1.0 / 39.37007874  # mil -> mm

lines = b['copper']['lines']
vias = b['copper']['vias']
pours = b['copper']['pours']
regions = b['copper']['regions']
comps = b['components']

hv_lines = [t for t in lines if t.get('net') in hv_nets]
selv_lines = [t for t in lines if t.get('net') and t.get('net') not in hv_nets]

def seg_seg_dist(x1,y1,x2,y2, x3,y3,x4,y4):
    def pt_seg(px,py,ax,ay,bx,by):
        dx,dy = bx-ax, by-ay
        if dx==0 and dy==0: return math.hypot(px-ax, py-ay)
        t = max(0.0, min(1.0, ((px-ax)*dx + (py-ay)*dy)/(dx*dx+dy*dy)))
        return math.hypot(px-(ax+t*dx), py-(ay+t*dy))
    return min(
        pt_seg(x1,y1,x3,y3,x4,y4), pt_seg(x2,y2,x3,y3,x4,y4),
        pt_seg(x3,y3,x1,y1,x2,y2), pt_seg(x4,y4,x1,y1,x2,y2)
    )

for lay_id, lay_name in [(1, 'Top Layer (L1)'), (2, 'Bottom Layer (L2)')]:
    md = 999.0
    pair = None
    for ht in [t for t in hv_lines if t['layer'] == lay_id]:
        for st in [t for t in selv_lines if t['layer'] == lay_id]:
            d = (seg_seg_dist(ht['startX'],ht['startY'],ht['endX'],ht['endY'], st['startX'],st['startY'],st['endX'],st['endY']) - (ht.get('lineWidth',0)+st.get('lineWidth',0))/2.0) * M
            if d < md:
                md = d
                pair = (ht.get('net'), st.get('net'), round(ht['endX']*M,1), round(ht['endY']*M,1), round(st['startX']*M,1), round(st['startY']*M,1))
    print(f"Same-layer HV-to-SELV min track creepage [{lay_name}]: {md:.2f} mm  pair={pair}")

hv_pads = []
for c in comps:
    for p in c['pads']:
        if p.get('net') in hv_nets:
            hv_pads.append((c['designator'], str(p.get('padNumber','')), p.get('net'), p['x'], p['y'], max(p.get('width',30), p.get('height',30))/2.0))

for lay_id, lay_name in [(1, 'Top Layer (L1)'), (2, 'Bottom Layer (L2)')]:
    md = 999.0
    pair = None
    for des, pnum, hnet, hx, hy, hr in hv_pads:
        for st in [t for t in selv_lines if t['layer'] == lay_id]:
            dx, dy = st['endX']-st['startX'], st['endY']-st['startY']
            if dx==0 and dy==0: d0 = math.hypot(hx-st['startX'], hy-st['startY'])
            else:
                tt = max(0.0, min(1.0, ((hx-st['startX'])*dx+(hy-st['startY'])*dy)/(dx*dx+dy*dy)))
                d0 = math.hypot(hx-(st['startX']+tt*dx), hy-(st['startY']+tt*dy))
            d = (d0 - hr - st.get('lineWidth',0)/2.0) * M
            if d < md:
                md = d
                pair = (f"{des}.{pnum}({hnet})", st.get('net'), round(hx*M,1), round(hy*M,1), round(st['startX']*M,1), round(st['startY']*M,1))
    print(f"Same-layer HV-pad to SELV-track min creepage [{lay_name}]: {md:.2f} mm  pair={pair}")

# PIL crisp renderer: 12 px/mm -> 170mm = 2040px, 105mm = 1260px + margins
S = 12.0
PAD_X, PAD_Y = 70, 80
IMG_W = int(170 * S + 2 * PAD_X)
IMG_H = int(105 * S + 2 * PAD_Y)

def tx(x_mm): return int(round(PAD_X + x_mm * S))
def ty(y_mm): return int(round(PAD_Y + (105.0 - y_mm) * S))

try:
    font_sm = ImageFont.truetype("arial.ttf", 12)
    font_md = ImageFont.truetype("arialbd.ttf", 16)
    font_lg = ImageFont.truetype("arialbd.ttf", 22)
except Exception:
    font_sm = font_md = font_lg = ImageFont.load_default()

def render_pil(mode, out_png, title):
    img = Image.new("RGBA", (IMG_W, IMG_H), (12, 16, 22, 255))
    overlay = Image.new("RGBA", (IMG_W, IMG_H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    ov = ImageDraw.Draw(overlay)

    # Board outline
    dr.rounded_rectangle([tx(0), ty(105), tx(170), ty(0)], radius=int(3*S), fill=(22, 36, 28, 255), outline=(240, 192, 64, 255), width=3)

    # Pours
    for pr in pours:
        lay = pr.get('layer')
        if (mode == 'top' and lay != 1) or (mode == 'bot' and lay != 2):
            continue
        src = pr.get('source', [])
        pts = []
        i = 0
        while i < len(src):
            if isinstance(src[i], str):
                i += 1; continue
            pts.append((tx(src[i]*M), ty(src[i+1]*M))); i += 2
        if len(pts) >= 3:
            net = pr.get('net', '')
            col = (255, 175, 40, 85) if net == '+3V3' else ((210, 50, 50, 38) if lay == 1 else (40, 110, 220, 42))
            ov.polygon(pts, fill=col, outline=col[:3]+(160,))

    # Keepouts
    for rg in regions:
        bb = rg.get('bbox')
        if not bb: continue
        x0, y0, x1, y1 = bb['minX']*M, bb['minY']*M, bb['maxX']*M, bb['maxY']*M
        is_ant = x0 > 90
        col = (255, 70, 170, 55) if is_ant else (255, 140, 0, 30)
        ocol = (255, 70, 170, 220) if is_ant else (255, 150, 0, 200)
        ov.rectangle([tx(x0), ty(y1), tx(x1), ty(y0)], fill=col, outline=ocol, width=2)

    img = Image.alpha_composite(img, overlay)
    dr = ImageDraw.Draw(img)

    # Tracks
    def draw_tracks(lay_id, col_selv, col_hv):
        for t in lines:
            if t['layer'] != lay_id: continue
            is_hv = t.get('net') in hv_nets
            w_px = max(2, int(round(t.get('lineWidth', 10) * M * S)))
            c = col_hv if is_hv else col_selv
            x1, y1, x2, y2 = tx(t['startX']*M), ty(t['startY']*M), tx(t['endX']*M), ty(t['endY']*M)
            dr.line([(x1, y1), (x2, y2)], fill=c, width=w_px)
            r = w_px // 2
            if r >= 2:
                dr.ellipse([x1-r, y1-r, x1+r, y1+r], fill=c)
                dr.ellipse([x2-r, y2-r, x2+r, y2+r], fill=c)

    if mode in ('bot', 'both'):
        draw_tracks(2, (59, 130, 246, 235), (0, 212, 255, 255))
    if mode in ('top', 'both'):
        draw_tracks(1, (239, 68, 68, 240), (255, 153, 0, 255))

    # Component outlines & pads
    for c in comps:
        bb = c.get('bbox')
        if bb and mode in ('top', 'both'):
            x0, y0, x1, y1 = bb['minX']*M, bb['minY']*M, bb['maxX']*M, bb['maxY']*M
            dr.rectangle([tx(x0), ty(y1), tx(x1), ty(y0)], outline=(200, 212, 225, 150), width=1)
        for p in c['pads']:
            lay = p.get('layer', 1)
            if mode == 'bot' and lay == 1: continue
            if mode == 'top' and lay == 2: continue
            px, py = p['x']*M, p['y']*M
            pw, ph = max(0.4, p.get('width', 20)*M), max(0.4, p.get('height', 20)*M)
            rot = p.get('rotation', 0) % 180
            if 45 < rot < 135: pw, ph = ph, pw
            pcol = (234, 179, 8, 255) if lay == 12 else ((251, 113, 133, 255) if lay == 1 else (96, 165, 250, 255))
            dr.rectangle([tx(px-pw/2), ty(py+ph/2), tx(px+pw/2), ty(py-ph/2)], fill=pcol, outline=(20, 20, 20, 255), width=1)
        if bb and mode in ('top', 'both'):
            cx = (bb['minX']+bb['maxX'])*0.5*M
            cy = (bb['minY']+bb['maxY'])*0.5*M
            dr.text((tx(cx)-10, ty(cy)-6), c['designator'], fill=(245, 248, 252, 220), font=font_sm)

    # Vias
    for v in vias:
        vx, vy = tx(v['x']*M), ty(v['y']*M)
        is_gnd = v.get('net') == 'GND'
        dr.ellipse([vx-4, vy-4, vx+4, vy+4], fill=(34, 197, 94, 255) if is_gnd else (226, 232, 240, 255), outline=(0,0,0,255))
        dr.ellipse([vx-2, vy-2, vx+2, vy+2], fill=(12, 16, 22, 255))

    # M3 Mounting holes
    for mx, my in [(5.5,5.5),(164.5,5.5),(5.5,99.5),(164.5,99.5)]:
        cx, cy = tx(mx), ty(my)
        r = int(1.6 * S)
        dr.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(12, 16, 22, 255), outline=(250, 204, 21, 255), width=2)

    # Isolation line & annotations
    dr.line([(tx(59.44), ty(105)), (tx(59.44), ty(0))], fill=(250, 180, 40, 220), width=2)
    dr.text((tx(60.5), ty(103.5)), "SELV GND POUR EDGE (X=59.44mm | Gap 9.57mm from HV)", fill=(250, 204, 21, 255), font=font_md)
    dr.text((tx(2), ty(103.5)), "AC 220V HV ZONE (NO SELV POUR)", fill=(255, 160, 40, 255), font=font_md)
    dr.text((tx(109.5), ty(103.5)), "ANTENNA KEEPOUT", fill=(255, 110, 190, 255), font=font_md)
    dr.text((PAD_X, 22), title, fill=(248, 250, 252, 255), font=font_lg)
    dr.text((PAD_X, IMG_H - 42),
            "Legend: Orange=HV Top (2oz) | Cyan=HV Bottom (2oz) | Red=SELV Top | Blue=SELV Bottom | Gold=TH Pad | Green=GND Via | Yellow Box=U3 +3V3 Thermal Pour",
            fill=(180, 200, 220, 255), font=font_md)

    img.convert("RGB").save(out_png)
    print("Rendered:", out_png)

render_pil('both', r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\pcb1_gate6_routed.png',
           'SmartOutlet_v2 (170x105mm, 2-Layer 2oz) — Gate 6 Routed PCB (Native DRC: 0 Errors, 67/67 Nets)')
render_pil('top', r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\pcb1_gate6_top.png',
           'SmartOutlet_v2 — Top Layer (L1) + HV Top + U3 AMS1117 +3V3 Thermal Pour + Top GND Pour')
render_pil('bot', r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\pcb1_gate6_bottom.png',
           'SmartOutlet_v2 — Bottom Layer (L2) + HV Bottom Spines + Bottom SELV GND Pour')
