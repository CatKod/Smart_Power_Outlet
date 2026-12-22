import csv, hashlib, shutil, zipfile
from pathlib import Path

FAB = Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\fab')
ORD = FAB / 'order_jlcpcb'
ORD.mkdir(parents=True, exist_ok=True)

# 1. Copy & deeply verify Gerber_SmartOutlet_v2_2oz.zip
src_gz = FAB / 'Gerber_SmartOutlet_v2_2oz.zip'
dst_gz = ORD / 'Gerber_SmartOutlet_v2_2oz.zip'
shutil.copyfile(src_gz, dst_gz)

REQUIRED_GERBERS = [
    'Gerber_TopLayer.GTL',
    'Gerber_BottomLayer.GBL',
    'Gerber_TopSilkscreenLayer.GTO',
    'Gerber_BottomSilkscreenLayer.GBO',
    'Gerber_TopSolderMaskLayer.GTS',
    'Gerber_BottomSolderMaskLayer.GBS',
    'Gerber_TopPasteMaskLayer.GTP',
    'Gerber_BoardOutlineLayer.GKO',
    'Drill_PTH_Through.DRL',
    'Drill_NPTH_Through.DRL',
    'Drill_PTH_Through_Via.DRL',
]
zf = zipfile.ZipFile(dst_gz)
names = set(zf.namelist())
missing_layers = [f for f in REQUIRED_GERBERS if f not in names]
assert not missing_layers, f"Missing Gerber layers: {missing_layers}"
gts = zf.read('Gerber_TopSolderMaskLayer.GTS').decode('ascii', errors='replace')
has_ap = '%ADD10C,2.3*%' in gts
has_p1 = 'G01X1550000Y8100000D02*' in gts
has_p2 = 'G01X2100000Y7550000D01*' in gts
has_p3 = 'G01X2100000Y7000000D01*' in gts
assert has_ap and has_p1 and has_p2 and has_p3, "Top Solder Mask 2.3mm tinning window missing!"
print(f"[OK] Gerber verified: {len(names)} files, all {len(REQUIRED_GERBERS)} mandatory layers present, GTS 2.3mm J1.1->F1.1 tinning window CONFIRMED!")
print(f"     SHA256 = {hashlib.sha256(dst_gz.read_bytes()).hexdigest()}")

# 2. Split BOM into BOM_JLCPCB_SMT_only.csv (header: Comment,Designator,Footprint,LCSC Part #)
#    and BOM_TH_hand_solder.csv (hand-solder TH parts with explicit 10A/250V F1 note!)
TH_DESIG = {
    'PS1', 'K1', 'K2', 'K3', 'F1', 'RV1',
    'J1', 'J2', 'J3', 'J4', 'CN1B',
    'D1', 'D2', 'D3',
    'J_EXP_3V3', 'J_EXP_GND', 'J_EXP_SIG', 'J_I2C'
}

def clean_comment(s):
    return s.replace('Ω', 'R').replace('kR', 'k').strip()

smt_rows = []
th_rows = []
smt_des_set = set()
th_des_set = set()

with open(FAB / 'BOM_SmartOutlet_v2_JLCPCB.csv', encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f):
        des_list = [d.strip() for d in r['Designator'].split(',') if d.strip()]
        lcsc = r['LCSC Part #'].strip()
        assert lcsc.startswith('C') and lcsc[1:].isdigit(), f"Invalid LCSC code: {lcsc} for {r['Designator']}"
        is_th = all(d in TH_DESIG for d in des_list)
        is_smt = all(d not in TH_DESIG for d in des_list)
        assert is_th or is_smt, f"Mixed TH/SMD row: {des_list}"
        if is_th:
            note = ''
            if 'F1' in des_list:
                note = 'BAT BUOC thay cau chi 10A/250V ong 5x20mm (ma C22447836 16A chi dung giu footprint)'
            elif 'PS1' in des_list:
                note = 'Nguon cach ly 5W/1.0A (HLK-5M05), han tay sau cung'
            elif 'K1' in des_list:
                note = 'Relay Omron 5VDC 10A/250VAC'
            elif 'J1' in des_list:
                note = 'Terminal AC 220V (J1=IN, J2/J3/J4=CH1/CH2/CH3 OUT)'
            th_rows.append((clean_comment(r['Comment']), r['Designator'], r['Footprint'], lcsc, len(des_list), note))
            th_des_set.update(des_list)
        else:
            smt_rows.append((clean_comment(r['Comment']), r['Designator'], r['Footprint'], lcsc))
            smt_des_set.update(des_list)

smt_bom_path = ORD / 'BOM_JLCPCB_SMT_only.csv'
with open(smt_bom_path, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
    for row in smt_rows:
        w.writerow(row)

th_bom_path = ORD / 'BOM_TH_hand_solder.csv'
with open(th_bom_path, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #', 'Quantity', 'Hand-Solder Note'])
    for row in th_rows:
        w.writerow(row)

print(f"\n[OK] BOM_JLCPCB_SMT_only.csv : {len(smt_rows)} unique rows | {len(smt_des_set)} SMD parts (100% clean LCSC C-codes)")
print(f"[OK] BOM_TH_hand_solder.csv  : {len(th_rows)} unique rows  | {len(th_des_set)} TH parts")
assert len(smt_des_set) + len(th_des_set) == 78, "Total parts must equal 78!"

# 3. Generate CPL_JLCPCB_SMT_only.csv matching BOM_JLCPCB_SMT_only.csv 1:1
#    Header: Designator,Mid X,Mid Y,Layer,Rotation | Layer: T->Top, B->Bottom | mm units preserved
cpl_rows = []
cpl_des_set = set()
layers_seen = set()
with open(FAB / 'CPL_SmartOutlet_v2_JLCPCB.csv', encoding='utf-8-sig', newline='') as f:
    for r in csv.DictReader(f):
        des = r['Designator'].strip()
        if des not in smt_des_set:
            continue
        lay_raw = r['Layer'].strip().upper()
        lay = 'Top' if lay_raw in ('T', 'TOP') else ('Bottom' if lay_raw in ('B', 'BOTTOM') else r['Layer'].strip())
        layers_seen.add(lay)
        mx = r['Mid X'].strip()
        my = r['Mid Y'].strip()
        if not mx.lower().endswith('mm'): mx += 'mm'
        if not my.lower().endswith('mm'): my += 'mm'
        rot = r['Rotation'].strip()
        cpl_rows.append((des, mx, my, lay, rot))
        cpl_des_set.add(des)

assert cpl_des_set == smt_des_set, f"1:1 mismatch! BOM-CPL={smt_des_set - cpl_des_set}, CPL-BOM={cpl_des_set - smt_des_set}"

cpl_smt_path = ORD / 'CPL_JLCPCB_SMT_only.csv'
with open(cpl_smt_path, 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for row in cpl_rows:
        w.writerow(row)

print(f"[OK] CPL_JLCPCB_SMT_only.csv : {len(cpl_rows)} SMD parts | 1:1 MATCH with BOM_JLCPCB_SMT_only.csv | Layers={sorted(layers_seen)}")

print("\n=== COMPLETE order_jlcpcb/ INVENTORY ===")
for p in sorted(ORD.iterdir()):
    print(f"  {p.name:34s} | {p.stat().st_size:8,d} bytes | SHA256={hashlib.sha256(p.read_bytes()).hexdigest()[:16]}...")

print("\n=== PREVIEW: BOM_JLCPCB_SMT_only.csv (first 5) ===")
for ln in smt_bom_path.read_text(encoding='utf-8').splitlines()[:6]:
    print(" ", ln)
print("\n=== PREVIEW: CPL_JLCPCB_SMT_only.csv (first 5) ===")
for ln in cpl_smt_path.read_text(encoding='utf-8').splitlines()[:6]:
    print(" ", ln)
print("\n=== PREVIEW: BOM_TH_hand_solder.csv (all rows) ===")
for ln in th_bom_path.read_text(encoding='utf-8').splitlines():
    print(" ", ln)
