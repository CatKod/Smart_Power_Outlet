import subprocess, json, base64, hashlib, zipfile, io, sys
from pathlib import Path

EP = r'D:\Program Files\easyeda-pro\easyeda-pro.exe'
SID = 'be89ae0b-854b-4754-a1bf-ee55a546cce6'
JS = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi\export_step_chunked.js'
TMP = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\step_tmp.json')

out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\fab\SmartOutlet_v2_VN_DIY_3D.step')

def invoke(args_dict):
    if TMP.exists(): TMP.unlink()
    with open(TMP, 'wb') as fout:
        subprocess.run([EP, 'invoke', '--session', SID, '--code-file', JS, '--args', json.dumps(args_dict), '--timeout', '180000'], stdout=fout, stderr=subprocess.PIPE)
    raw = TMP.read_text(encoding='utf-8', errors='replace').strip()
    resp = json.loads(raw[raw.find('{'):])
    if not resp.get('ok'):
        raise RuntimeError(str(resp.get('error')))
    return resp['value']

meta = invoke({"op": "generate"})
total = meta['size']
print(f"Generated 3D STEP: name={meta['name']} size={total:,} bytes")

chunks = []
pos = 0
CHUNK = 3_000_000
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

out_path.write_bytes(data)
sha = hashlib.sha256(data).hexdigest()
print(f"SAVED: {out_path} ({len(data):,} bytes, sha256={sha[:16]})")
