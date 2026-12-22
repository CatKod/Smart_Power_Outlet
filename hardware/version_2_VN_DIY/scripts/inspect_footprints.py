import json, zipfile, sqlite3, tempfile, os

# 1. Inspect dump keys and HV tracks
d = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\pcb_vn_diy_dump.json', encoding='utf-8'))
MIL = 39.37007874
print('=== DUMP KEYS ===')
print({k: len(v) if isinstance(v, list) else type(v).__name__ for k, v in d.items()})

hv_nets = {'PE', 'HV_N', '$2N38', 'HV_L_FUSED', '$4N277', '$4N290', '$4N303'}
print('\n=== HV TRACKS ===')
for t in d.get('lines', []):
    if t.get('net') in hv_nets or t.get('layerId') == 5:
        print(f"  id={t.get('primitiveId')} net={t.get('net')} L={t.get('layerId')} w={round(t.get('lineWidth',0)/MIL,2)}mm ({round(t.get('startX',0)/MIL,2)},{round(t.get('startY',0)/MIL,2)})->({round(t.get('endX',0)/MIL,2)},{round(t.get('endY',0)/MIL,2)})")

# Also check polylines / fills / regions on layer 5
for key in ['polylines', 'fills', 'regions', 'pours', 'vias']:
    items = d.get(key, [])
    matches = [x for x in items if x.get('net') in hv_nets or x.get('layerId') == 5 or x.get('layer') == 5]
    if matches:
        print(f'\n=== {key.upper()} (HV or L5): {len(matches)} ===')
        for m in matches[:20]:
            print(' ', str(m)[:200])

# 2. Check J1 and F1 silkscreen in Gerber_TopSilkscreenLayer.GTO
gz = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\fab\Gerber_SmartOutlet_v2_VN_DIY_2oz.zip'
with zipfile.ZipFile(gz, 'r') as z:
    gto_name = [n for n in z.namelist() if n.endswith('.GTO')][0]
    gto = z.read(gto_name).decode('utf-8', errors='ignore')
    print('\n=== GTO HEADER ===')
    for l in gto.splitlines()[:25]:
        print(' ', l)

# 3. Check epru sqlite tables for footprint geometry of J1 (DB128H) and F1 (BLX-A)
epro = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\fab\SmartOutlet_v2_VN_DIY_final.epro2'
with zipfile.ZipFile(epro, 'r') as z:
    epru_bytes = z.read('SmartOutlet_v2_VN_DIY.epru')
    tf = tempfile.NamedTemporaryFile(delete=False, suffix='.epru')
    tf.write(epru_bytes)
    tf.close()
try:
    con = sqlite3.connect(tf.name)
    cur = con.cursor()
    tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    print('\n=== EPRU TABLES ===', tables)
    for tbl in tables:
        cols = [r[1] for r in cur.execute(f"PRAGMA table_info({tbl})").fetchall()]
        cnt = cur.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        print(f"  {tbl} ({cnt}): {cols}")
    con.close()
finally:
    os.unlink(tf.name)
