p = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\SmartOutlet_v2\pcb\PCB1.epcb2'
lines = open(p, encoding='utf-8', errors='replace').readlines()
print("Total lines in PCB1.epcb2:", len(lines))
for i, ln in enumerate(lines, 1):
    s = ln.strip()
    if any(k in s for k in ['"LAYER"', '"STACKUP"', '"POUR"', '0.035', '1.378', 'copperThickness', 'removeIsland', 'deadCopper', 'STACK']):
        print(f"L{i}: {s[:220]}")
