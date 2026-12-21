p = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\SmartOutlet_v2\pcb\PCB1.epcb2'
for i, ln in enumerate(open(p, encoding='utf-8', errors='replace'), 1):
    if ln.startswith('{"type":"POUR"'):
        print(f"L{i}: {ln.strip()[:350]}")
