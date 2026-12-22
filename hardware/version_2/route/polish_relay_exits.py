import json, subprocess

EXE = r'C:\Users\kimvi\.local\bin\easyeda.exe'
DOC = '4a4f36dcaad0929a'
b = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_gate6_final.json', encoding='utf-8'))

# Find Top Layer tracks in X = 45..61 mm (1770..2400 mil) for K1/K2/K3 coil pins -> D1/D2/D3
M = 1.0 / 39.37007874
to_del = []
for t in b['copper']['lines']:
    if t['layer'] == 1 and t.get('net') in ('+5V', '$4N274', '$4N287', '$4N300'):
        x1, x2 = t['startX']*M, t['endX']*M
        if min(x1, x2) < 55.0 and max(x1, x2) < 62.0:
            print(f"  DEL {t['primitiveId']} net={t['net']:8s} ({x1:.2f},{t['startY']*M:.2f})->({x2:.2f},{t['endY']*M:.2f}) w={t['lineWidth']}")
            to_del.append(t['primitiveId'])

def cli(args):
    p = subprocess.run([EXE] + args, capture_output=True, text=True)
    if p.returncode != 0:
        print("ERR:", args[:4], p.stderr[:200])
    return p.returncode

if to_del:
    cli(['pcb', 'track-delete', '--doc', DOC, '--ids', ','.join(to_del)])

# Replace with pure horizontal exits past X=57.0mm (far right of K*.1 COM at X=48.87mm!), then 45° into D1/D2/D3 at X=60.50mm!
# Exact coordinates (mm -> mil):
#   K1.2 (46.32, 70.00) -> (58.60, 70.00) -> D1.2 (60.50, 68.10)  net=$4N274
#   K1.5 (46.32, 58.00) -> (58.60, 58.00) -> D1.1 (60.50, 59.90)  net=+5V
#   K2.2 (46.32, 48.00) -> (58.60, 48.00) -> D2.2 (60.50, 46.10)  net=$4N287
#   K2.5 (46.32, 36.00) -> (58.60, 36.00) -> D2.1 (60.50, 37.90)  net=+5V
#   K3.2 (46.32, 26.00) -> (58.60, 26.00) -> D3.2 (60.50, 24.10)  net=$4N300
#   K3.5 (46.32, 14.00) -> (58.60, 14.00) -> D3.1 (60.50, 15.90)  net=+5V
K = 39.37007874
new_segs = [
    ('$4N274', 14, 46.32, 70.00, 58.60, 70.00), ('$4N274', 14, 58.60, 70.00, 60.50, 68.10),
    ('+5V',    18, 46.32, 58.00, 58.60, 58.00), ('+5V',    18, 58.60, 58.00, 60.50, 59.90),
    ('$4N287', 14, 46.32, 48.00, 58.60, 48.00), ('$4N287', 14, 58.60, 48.00, 60.50, 46.10),
    ('+5V',    18, 46.32, 36.00, 58.60, 36.00), ('+5V',    18, 58.60, 36.00, 60.50, 37.90),
    ('$4N300', 14, 46.32, 26.00, 58.60, 26.00), ('$4N300', 14, 58.60, 26.00, 60.50, 24.10),
    ('+5V',    18, 46.32, 14.00, 58.60, 14.00), ('+5V',    18, 58.60, 14.00, 60.50, 15.90),
]
for net, w, x1, y1, x2, y2 in new_segs:
    cli(['pcb', 'track', '--doc', DOC, '--net', net, '--layer', '1', '--width', str(w),
         '--x1', f'{x1*K:.2f}', '--y1', f'{y1*K:.2f}', '--x2', f'{x2*K:.2f}', '--y2', f'{y2*K:.2f}'])
print("Replaced 6 K1-K3 coil exits with straight horizontal clearance runs!")

cli(['pcb', 'pour-rebuild', '--doc', DOC])
cli(['pcb', 'save', '--doc', DOC])
