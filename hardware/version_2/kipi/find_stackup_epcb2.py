p = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\SmartOutlet_v2\pcb\PCB1.epcb2'
for i, ln in enumerate(open(p, encoding='utf-8', errors='replace'), 1):
    s = ln.strip()
    if s.startswith('{"type":"LAYER"') and ('"TOP"' in s or '"BOTTOM"' in s):
        print(f"L{i}: {s}")
    elif any(k in s for k in ['"STACK', '"LAMINAT', '0.035', '1.378', '1.379', 'thickness', 'copperWeight', 'oz']):
        if len(s) < 600:
            print(f"L{i}: {s}")
        else:
            print(f"L{i} (len={len(s)}): {s[:300]}")
