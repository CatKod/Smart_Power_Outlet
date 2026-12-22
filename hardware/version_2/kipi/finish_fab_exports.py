import subprocess, json, base64, hashlib, zipfile, csv, io
from pathlib import Path

EP = r'D:\Program Files\easyeda-pro\easyeda-pro.exe'
SID = 'a795f88e-ab89-48fa-a341-5986e474748e'
JS = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi\export_step_chunked.js'
TMP = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi\step_tmp.json')
FAB = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\fab')

def invoke(args_dict):
    if TMP.exists(): TMP.unlink()
    with open(TMP, 'wb') as fout:
        subprocess.run([EP, 'invoke', '--session', SID, '--code-file', JS, '--args', json.dumps(args_dict), '--timeout', '120000'], stdout=fout, stderr=subprocess.PIPE)
    raw = TMP.read_text(encoding='utf-8', errors='replace').strip()
    resp = json.loads(raw[raw.find('{'):])
    if not resp.get('ok'):
        raise RuntimeError(str(resp.get('error')))
    return resp['value']

print("=== 1. Streaming Official 3D STEP from EasyEDA Pro ===")
meta = invoke({"op": "generate"})
total = meta['size']
print(f"Generated 3D STEP in memory: name={meta['name']} size={total:,} bytes")

chunks = []
pos = 0
CHUNK = 3_000_000  # 3 MB raw -> 4 MB base64 (well under 8 MB limit)
while pos < total:
    c = invoke({"op": "chunk", "start": pos, "len": CHUNK})
    chunks.append(base64.b64decode(c['b64']))
    pos = c['end']
    print(f"  Received {pos:,}/{total:,} bytes")

data = b''.join(chunks)
if data[:2] == b'PK':
    zf = zipfile.ZipFile(io.BytesIO(data))
    step_names = [n for n in zf.namelist() if n.lower().endswith(('.step', '.stp'))]
    print("  Extracted STEP from ZIP:", step_names)
    data = zf.read(step_names[0])

step_path = FAB / 'SmartOutlet_v2_3D.step'
step_path.write_bytes(data)
sha = hashlib.sha256(data).hexdigest()
hdr = data[:240].decode('ascii', errors='replace').splitlines()[:5]
print(f"SAVED 3D STEP: {step_path.name} | {len(data):,} bytes | sha256={sha[:16]}...")
print("STEP Header:", hdr)

print("\n=== 2. Build & Audit JLCPCB BOM (All 29 Line Items / 78 Parts) ===")
raw_bom = FAB / 'BOM_SmartOutlet_v2_EasyEDA_raw.csv'
txt = raw_bom.read_bytes()
dec = txt.decode('utf-16') if txt[:2] in (b'\xff\xfe', b'\xfe\xff') else txt.decode('utf-8-sig', errors='replace')
rows = list(csv.reader(io.StringIO(dec), delimiter='\t' if '\t' in dec.splitlines()[0] else ','))
hdr = [h.strip() for h in rows[0]]
def bcol(cands):
    for c in cands:
        for i, h in enumerate(hdr):
            if h.lower() == c.lower() or c.lower() in h.lower(): return i
    return -1

i_des = bcol(['Designator'])
i_com = bcol(['Comment'])
i_val = bcol(['Value'])
i_fp  = bcol(['Footprint'])
i_mpn = bcol(['Manufacturer Part'])
i_mfr = bcol(['Manufacturer'])
i_sup = bcol(['Supplier Part'])
i_qty = bcol(['Quantity'])

lcsc_ref = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\docs\lcsc_resolved.json', encoding='utf-8-sig'))
# Build lookup by LCSC code if available
ref_by_code = {}
if isinstance(lcsc_ref, list):
    for it in lcsc_ref:
        c = it.get('lcsc') or it.get('code') or it.get('supplierPart')
        if c: ref_by_code[c] = it
elif isinstance(lcsc_ref, dict):
    for k, v in lcsc_ref.items():
        if isinstance(v, dict):
            c = v.get('lcsc') or v.get('code') or k
            ref_by_code[c] = v

jlc_bom = FAB / 'BOM_SmartOutlet_v2_JLCPCB.csv'
total_qty = 0
missing_lcsc = []
bom_audit = []
with open(jlc_bom, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #', 'Manufacturer Part', 'Quantity'])
    for r in rows[1:]:
        if not r or i_des < 0 or i_des >= len(r) or not r[i_des].strip(): continue
        des = r[i_des].strip()
        com = (r[i_com].strip() if 0 <= i_com < len(r) else '') or (r[i_val].strip() if 0 <= i_val < len(r) else '')
        fp  = r[i_fp].strip() if 0 <= i_fp < len(r) else ''
        mpn = r[i_mpn].strip() if 0 <= i_mpn < len(r) else ''
        lcsc = r[i_sup].strip() if 0 <= i_sup < len(r) else ''
        qty = int(r[i_qty].strip()) if (0 <= i_qty < len(r) and r[i_qty].strip().isdigit()) else len(des.split(','))
        total_qty += qty
        if not lcsc or not lcsc.startswith('C'):
            missing_lcsc.append((des, com, fp, lcsc))
        w.writerow([com, des, fp, lcsc, mpn, qty])
        bom_audit.append((com, des, fp, lcsc, mpn, qty))

print(f"JLCPCB BOM: {len(bom_audit)} unique lines | {total_qty} total components | missing LCSC: {len(missing_lcsc)}")
for com, des, fp, lcsc, mpn, qty in bom_audit:
    print(f"  {qty:2d}x | {lcsc:10s} | {com:22s} | {fp:32s} | {des}")

# Print complete fab/ SHA256 inventory
print("\n=== COMPLETE FAB/ RELEASE INVENTORY ===")
for p in sorted(FAB.iterdir()):
    if p.is_file():
        b_data = p.read_bytes()
        print(f"  {p.name:42s} | {len(b_data):10,d} bytes | SHA256: {hashlib.sha256(b_data).hexdigest()}")
