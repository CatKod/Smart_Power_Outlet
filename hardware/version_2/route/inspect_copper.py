import json
raw = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_copper.json', encoding='utf-8').read()
o, _ = json.JSONDecoder().raw_decode(raw[raw.find('{'):])
open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_board.json', 'w', encoding='utf-8').write(json.dumps(o))
res = o.get('result', o)

target_nets = {'PZEM_UART_TX', 'PZEM_UART_RX', 'RELAY1_CTRL', 'RELAY2_CTRL'}
print("=== PADS OF 4 INCOMPLETE NETS ===")
for c in res.get('components', []):
    des = c.get('designator', '')
    for p in c.get('pads', []):
        if p.get('net') in target_nets:
            print(f"  {p['net']:14s}: {des}.{p.get('number')} at ({p['x']:.1f}, {p['y']:.1f})")

print("\n=== U3 (AMS1117-3.3) PADS ===")
for c in res.get('components', []):
    if c.get('designator') == 'U3':
        print("  U3 bbox:", c.get('bbox'))
        for p in c.get('pads', []):
            print(f"  U3.{p.get('number')} net={p.get('net')} at ({p['x']:.1f}, {p['y']:.1f}) w={p.get('width')} h={p.get('height')}")

print("\n=== U1 EPAD (41) PADS ===")
for c in res.get('components', []):
    if c.get('designator') == 'U1':
        ep = [p for p in c.get('pads', []) if str(p.get('number')) == '41']
        print(f"  U1_41 count={len(ep)}:")
        for p in ep:
            print(f"    at ({p['x']:.1f}, {p['y']:.1f})")
