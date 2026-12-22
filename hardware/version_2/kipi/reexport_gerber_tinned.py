import subprocess, json, base64, hashlib, zipfile
from pathlib import Path

EP = r'D:\Program Files\easyeda-pro\easyeda-pro.exe'
SID = 'a795f88e-ab89-48fa-a341-5986e474748e'
JS = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi\export_one_mfg.js'
TMP = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi\gerber_re_tmp.json')
FAB = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\fab')

with open(TMP, 'wb') as fout:
    subprocess.run([EP, 'invoke', '--session', SID, '--code-file', JS, '--args', '{"kind":"gerber"}', '--timeout', '120000'], stdout=fout, stderr=subprocess.PIPE)
raw = TMP.read_text(encoding='utf-8', errors='replace').strip()
resp = json.loads(raw[raw.find('{'):])
assert resp.get('ok'), resp
data = base64.b64decode(resp['value']['b64'])
gz = FAB / 'Gerber_SmartOutlet_v2_2oz.zip'
gz.write_bytes(data)
sha_g = hashlib.sha256(data).hexdigest()
zf = zipfile.ZipFile(gz)
gts = zf.read('Gerber_TopSolderMaskLayer.GTS').decode('ascii', errors='replace')
print(f"Updated Gerber_SmartOutlet_v2_2oz.zip: {len(data):,} bytes | SHA256={sha_g}")
print(f"Gerber_TopSolderMaskLayer.GTS: {len(gts):,} bytes (was 10,288 bytes before tinning!)")
# Verify 2.30mm aperture (%ADD..C,2.30... or similar) in GTS!
for ln in gts.splitlines():
    if '2.3' in ln or '15500' in ln or '21000' in ln or '75500' in ln or '70000' in ln:
        print("  GTS MATCH:", ln[:100])

ep_data = (FAB / 'SmartOutlet_v2_gate8_final.epro2').read_bytes()
print(f"Updated SmartOutlet_v2_gate8_final.epro2: {len(ep_data):,} bytes | SHA256={hashlib.sha256(ep_data).hexdigest()}")
