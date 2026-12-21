import shutil, json

src = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\SmartOutlet_v2\pcb\PCB1.epcb2'
bak = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\kipi\PCB1_before_2oz.epcb2.bak'
shutil.copyfile(src, bak)

lines = open(src, encoding='utf-8').readlines()
changed = 0
for i, ln in enumerate(lines):
    if ln.startswith('{"type":"LAYER_PHYS"') and ('"zIndex":1000}' in ln or '"zIndex":1001}' in ln or '"zIndex":9000}' in ln):
        parts = ln.rstrip('\r\n').split('||')
        hdr = json.loads(parts[0])
        body_raw = parts[1].rstrip('|')
        body = json.loads(body_raw)
        if hdr['id'] == '["LAYER_PHYS",1]' and body.get('zIndex') == 1000:
            body['thickness'] = 2.756  # 0.0700 mm = 2 oz
            changed += 1
            print(f"Updated Top Copper L{i+1}: 1.379 -> 2.756 mil (0.070 mm = 2 oz)")
        elif hdr['id'] == '["LAYER_PHYS",361]' and body.get('zIndex') == 1001:
            body['thickness'] = 56.693 # 1.4400 mm FR4 core -> 1.44 + 2*0.07 + 2*0.01 = 1.60 mm total
            changed += 1
            print(f"Updated FR4 Core   L{i+1}: 59.449 -> 56.693 mil (1.440 mm, total board 1.60 mm)")
        elif hdr['id'] == '["LAYER_PHYS",2]' and body.get('zIndex') == 9000:
            body['thickness'] = 2.756  # 0.0700 mm = 2 oz
            changed += 1
            print(f"Updated Bot Copper L{i+1}: 1.378 -> 2.756 mil (0.070 mm = 2 oz)")
        lines[i] = parts[0] + '||' + json.dumps(body, separators=(',', ':')) + '|\n'

assert changed == 3, f"Expected 3 LAYER_PHYS updates, got {changed}"
open(src, 'w', encoding='utf-8', newline='\n').writelines(lines)
print("Successfully updated PCB1.epcb2 to 2 oz stackup!")
