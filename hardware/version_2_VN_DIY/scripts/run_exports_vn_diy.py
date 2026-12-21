import base64, json, subprocess, tempfile, os, zipfile, re

EXE = r"D:\Program Files\easyeda-pro\easyeda-pro.exe"
SID = "89507e9b-90b5-460e-80c6-6576aad2fa42"
JS = r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\export_mfg_vn_diy.js"
FAB = r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\fab"
os.makedirs(FAB, exist_ok=True)

# 1. Verify 2oz stackup in PCB1.epcb2
epcb2 = open(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\SmartOutlet_v2_VN_DIY\pcb\PCB1.epcb2", encoding='utf-8').read()
print("=== 2OZ STACKUP CHECK IN PCB1.epcb2 ===")
for line in epcb2.splitlines():
    if 'LAYER_PHYS' in line:
        print(" ", line[:160])

# 2. Export Gerber + BOM via EasyEDA Pro SDK
for kind, outname in [('gerber', 'Gerber_SmartOutlet_v2_VN_DIY_2oz.zip'), ('bom_csv', 'BOM_VN_DIY_raw.csv')]:
    tmp = tempfile.mktemp(suffix='.json')
    with open(tmp, 'w') as fh:
        subprocess.run([EXE, "invoke", "--session", SID, "--code-file", JS, "--args", json.dumps({"kind": kind})], stdout=fh, check=False)
    raw = open(tmp, encoding='utf-8', errors='replace').read().strip()
    os.remove(tmp)
    d = json.loads(raw[raw.find('{'):])
    assert d.get('ok'), f"Failed {kind}: {d}"
    val = d['value']
    data = base64.b64decode(val['b64'])
    outp = os.path.join(FAB, outname)
    open(outp, 'wb').write(data)
    print(f"Exported {outp} ({len(data)} bytes)")

# 3. Verify Gerber zip contents & Top Solder Mask 2.30mm aperture
gz = os.path.join(FAB, 'Gerber_SmartOutlet_v2_VN_DIY_2oz.zip')
with zipfile.ZipFile(gz) as z:
    names = z.namelist()
    print(f"\n=== GERBER ZIP ({len(names)} files) ===")
    for n in names:
        print(" ", n, z.getinfo(n).file_size)
    gts = [n for n in names if n.lower().endswith('.gts')]
    if gts:
        gts_txt = z.read(gts[0]).decode('utf-8', errors='ignore')
        m = re.findall(r'%ADD\d+C,2\.3\d*\*%', gts_txt)
        print("GTS 2.3mm tinning aperture check:", m)
