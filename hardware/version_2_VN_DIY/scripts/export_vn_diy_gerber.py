import subprocess, json, base64, hashlib, zipfile
from pathlib import Path

EP = r'D:\Program Files\easyeda-pro\easyeda-pro.exe'
SID = 'be89ae0b-854b-4754-a1bf-ee55a546cce6'
JS = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi\export_one_mfg.js'
TMP = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\gerber_tmp.json')
FAB = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\fab')

with open(TMP, 'wb') as fout:
    subprocess.run([EP, 'invoke', '--session', SID, '--code-file', JS, '--args', '{"kind":"gerber"}', '--timeout', '120000'], stdout=fout, stderr=subprocess.PIPE)
raw = TMP.read_text(encoding='utf-8', errors='replace').strip()
resp = json.loads(raw[raw.find('{'):])
assert resp.get('ok'), resp
data = base64.b64decode(resp['value']['b64'])
gz = FAB / 'Gerber_SmartOutlet_v2_VN_DIY_2oz.zip'
gz.write_bytes(data)
sha_g = hashlib.sha256(data).hexdigest()
zf = zipfile.ZipFile(gz)
names = zf.namelist()
gts = zf.read('Gerber_TopSolderMaskLayer.GTS').decode('ascii', errors='replace')
print(f"Updated {gz.name}: {len(data):,} bytes | {len(names)} files | SHA256={sha_g}")
print("Files:", names)
matches = [ln for ln in gts.splitlines() if ('2.3' in ln or '1650000' in ln or '2400000' in ln or '9108000' in ln or '9858000' in ln)]
print(f"GTS tinning matches ({len(matches)}):")
for ln in matches[:12]:
    print(" ", ln[:100])
