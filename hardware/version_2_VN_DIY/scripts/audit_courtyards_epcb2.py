import json, math, re
from pathlib import Path

epcb2_path = Path(r"D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\SmartOutlet_v2_VN_DIY\pcb\PCB1.epcb2")
txt = epcb2_path.read_text(encoding="utf-8", errors="replace")

# Parse EasyEDA Pro .epcb2 JSONL records (format: header_json||body_json or array records)
# Let's first inspect how components & footprints store silkscreen/courtyard/pad geometry in PCB1.epcb2!
lines = txt.splitlines()
print(f"Total lines in PCB1.epcb2: {len(lines)}")
types = {}
for ln in lines:
    if ln.startswith('['):
        try:
            arr = json.loads(ln)
            t = arr[0] if arr else "?"
            types[t] = types.get(t, 0) + 1
        except Exception:
            pass
    elif '||' in ln:
        try:
            h = json.loads(ln.split('||', 1)[0])
            t = h.get('type', '?')
            types[t] = types.get(t, 0) + 1
        except Exception:
            pass
print("Record types (top 25):", sorted(types.items(), key=lambda x: -x[1])[:25])
