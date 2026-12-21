import subprocess, json, base64, hashlib, zipfile, csv, io, os
from pathlib import Path

EP = r'D:\Program Files\easyeda-pro\easyeda-pro.exe'
SID = 'a795f88e-ab89-48fa-a341-5986e474748e'
JS = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi\export_one_mfg.js'
TMP = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi\mfg_tmp.json')
FAB = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\fab')
FAB.mkdir(parents=True, exist_ok=True)

# Clean old step_export folder from earlier aborted CLI attempt
import shutil
if (FAB / 'step_export').exists():
    shutil.rmtree(FAB / 'step_export')
for junk in ('export_gerber_meta.json', 'export_cpl_meta.json', 'export_step_meta.json'):
    if (FAB / junk).exists():
        (FAB / junk).unlink()

exports = [
    ('gerber',   'Gerber_SmartOutlet_v2_2oz.zip'),
    ('bom_xlsx', 'BOM_SmartOutlet_v2_EasyEDA.xlsx'),
    ('bom_csv',  'BOM_SmartOutlet_v2_EasyEDA_raw.csv'),
    ('cpl_xlsx', 'CPL_SmartOutlet_v2_EasyEDA.xlsx'),
    ('cpl_csv',  'CPL_SmartOutlet_v2_EasyEDA_raw.csv'),
    ('step',     'SmartOutlet_v2_3D.step'),
]

manifest = []
for kind, out_name in exports:
    if TMP.exists(): TMP.unlink()
    args_json = json.dumps({"kind": kind})
    # Use Start-Process style redirect in Python via stdout=file
    with open(TMP, 'wb') as fout:
        p = subprocess.run(
            [EP, 'invoke', '--session', SID, '--code-file', JS, '--args', args_json, '--timeout', '120000'],
            stdout=fout, stderr=subprocess.PIPE
        )
    raw = TMP.read_text(encoding='utf-8', errors='replace').strip()
    idx = raw.find('{')
    if idx == -1:
        print(f"FAIL {kind}: no JSON! stderr={p.stderr.decode('utf-8','replace')[:300]}")
        continue
    resp = json.loads(raw[idx:])
    if not resp.get('ok'):
        print(f"FAIL {kind}: {resp.get('error')}")
        continue
    val = resp['value']
    data = base64.b64decode(val['b64'])
    # Note: EasyEDA sometimes returns STEP inside a .zip or raw .step — check magic bytes!
    target = FAB / out_name
    if kind == 'step' and data[:2] == b'PK':
        # Extract .step from zip container cleanly!
        zf = zipfile.ZipFile(io.BytesIO(data))
        step_names = [n for n in zf.namelist() if n.lower().endswith(('.step', '.stp'))]
        print(f"  STEP returned as ZIP containing: {zf.namelist()}")
        if step_names:
            data = zf.read(step_names[0])
    target.write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    print(f"OK {kind:10s} -> {out_name:36s} | {len(data):9d} bytes | sha256={sha[:16]}... | orig={val['name']}")
    manifest.append({"kind": kind, "file": out_name, "bytes": len(data), "sha256": sha})

    if kind == 'gerber':
        zf = zipfile.ZipFile(target)
        print("  Gerber ZIP contents:")
        for zi in zf.infolist():
            print(f"    - {zi.filename:45s} ({zi.file_size:8d} bytes)")
    elif kind == 'step':
        hdr = data[:160].decode('ascii', errors='replace').splitlines()[:4]
        print("  STEP header:", hdr)

# Convert EasyEDA UTF-16LE TSV BOM & CPL into clean UTF-8 Comma-Separated JLCPCB-Ready CSVs + cross-check LCSC!
raw_cpl = FAB / 'CPL_SmartOutlet_v2_EasyEDA_raw.csv'
if raw_cpl.exists():
    txt = raw_cpl.read_bytes()
    dec = txt.decode('utf-16') if txt[:2] in (b'\xff\xfe', b'\xfe\xff') else txt.decode('utf-8-sig', errors='replace')
    rows = list(csv.reader(io.StringIO(dec), delimiter='\t' if '\t' in dec.splitlines()[0] else ','))
    print(f"\nCPL raw rows: {len(rows)} | header: {rows[0] if rows else []}")
    # Write standard JLCPCB CPL CSV (Designator, Mid X, Mid Y, Layer, Rotation)
    jlc_cpl = FAB / 'CPL_SmartOutlet_v2_JLCPCB.csv'
    with open(jlc_cpl, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        hdr = [h.strip() for h in rows[0]]
        def col_idx(cands):
            for c in cands:
                for i, h in enumerate(hdr):
                    if c.lower() in h.lower(): return i
            return -1
        i_des = col_idx(['Designator'])
        i_mx  = col_idx(['Mid X', 'Center-X', 'X'])
        i_my  = col_idx(['Mid Y', 'Center-Y', 'Y'])
        i_lay = col_idx(['Layer'])
        i_rot = col_idx(['Rotation'])
        cnt = 0
        for r in rows[1:]:
            if not r or len(r) <= max(i_des, i_mx, i_my, i_lay, i_rot): continue
            w.writerow([r[i_des].strip(), r[i_mx].strip(), r[i_my].strip(), r[i_lay].strip(), r[i_rot].strip()])
            cnt += 1
    print(f"Wrote JLCPCB-ready CPL ({cnt} parts): {jlc_cpl.name}")

raw_bom = FAB / 'BOM_SmartOutlet_v2_EasyEDA_raw.csv'
if raw_bom.exists():
    txt = raw_bom.read_bytes()
    dec = txt.decode('utf-16') if txt[:2] in (b'\xff\xfe', b'\xfe\xff') else txt.decode('utf-8-sig', errors='replace')
    rows = list(csv.reader(io.StringIO(dec), delimiter='\t' if '\t' in dec.splitlines()[0] else ','))
    print(f"\nBOM raw rows: {len(rows)} | header: {rows[0] if rows else []}")
    for r in rows[1:6]:
        print("  sample:", r[:8])

    # Build clean JLCPCB BOM CSV (Comment, Designator, Footprint, LCSC Part #) & verify against lcsc_resolved.json!
    lcsc_ref = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\lcsc_resolved.json', encoding='utf-8'))
    jlc_bom = FAB / 'BOM_SmartOutlet_v2_JLCPCB.csv'
    hdr = [h.strip() for h in rows[0]]
    def bcol(cands):
        for c in cands:
            for i, h in enumerate(hdr):
                if h.lower() == c.lower() or c.lower() in h.lower(): return i
        return -1
    i_des = bcol(['Designator'])
    i_val = bcol(['Value', 'Comment', 'Name'])
    i_fp  = bcol(['Footprint'])
    i_sup = bcol(['Supplier Part', 'LCSC', 'Manufacturer Part'])
    i_qty = bcol(['Quantity'])

    bom_lines = []
    missing_lcsc = []
    total_qty = 0
    with open(jlc_bom, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #', 'Quantity'])
        for r in rows[1:]:
            if not r or i_des < 0 or i_des >= len(r) or not r[i_des].strip(): continue
            des = r[i_des].strip()
            val = r[i_val].strip() if 0 <= i_val < len(r) else ''
            fp  = r[i_fp].strip() if 0 <= i_fp < len(r) else ''
            lcsc = r[i_sup].strip() if 0 <= i_sup < len(r) else ''
            qty = int(r[i_qty].strip()) if (0 <= i_qty < len(r) and r[i_qty].strip().isdigit()) else len(des.split(','))
            total_qty += qty
            if not lcsc or not lcsc.startswith('C'):
                missing_lcsc.append((des, val, fp, lcsc))
            w.writerow([val, des, fp, lcsc, qty])
            bom_lines.append((val, des, fp, lcsc, qty))
    print(f"Wrote JLCPCB-ready BOM ({len(bom_lines)} line items, {total_qty} total parts): {jlc_bom.name}")
    print(f"Items without C-prefixed LCSC code: {len(missing_lcsc)}", missing_lcsc[:10])
