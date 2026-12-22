import json
from pathlib import Path

b = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb1_gate6_final.json', encoding='utf-8'))
M = 1.0 / 39.37007874

# 1. Exact ESP32-S3-WROOM-1 pin-number -> GPIO mapping (official Espressif datasheet)
WROOM1_PIN_TO_GPIO = {
    '1':'GND', '2':'3V3', '3':'EN', '4':'GPIO4', '5':'GPIO5', '6':'GPIO6', '7':'GPIO7',
    '8':'GPIO15', '9':'GPIO16', '10':'GPIO17', '11':'GPIO18', '12':'GPIO8', '13':'GPIO19',
    '14':'GPIO20', '15':'GPIO3', '16':'GPIO46', '17':'GPIO9', '18':'GPIO10', '19':'GPIO11',
    '20':'GPIO12', '21':'GPIO13', '22':'GPIO14', '23':'GPIO21', '24':'GPIO47', '25':'GPIO48',
    '26':'GPIO45', '27':'GPIO0', '28':'GPIO35', '29':'GPIO36', '30':'GPIO37', '31':'GPIO38',
    '32':'GPIO39', '33':'GPIO40', '34':'GPIO41', '35':'GPIO42', '36':'GPIO44(RXD0)',
    '37':'GPIO43(TXD0)', '38':'GPIO2', '39':'GPIO1', '40':'GND', '41':'EPAD_GND'
}

print("=== LIVE PCB1 VERIFIED U1 (ESP32-S3-WROOM-1) PIN MAP ===")
u1_nets = {}
for c in b['components']:
    if c['designator'] == 'U1':
        seen = set()
        for p in sorted(c['pads'], key=lambda x: int(x['padNumber']) if str(x['padNumber']).isdigit() else 999):
            pn = str(p['padNumber'])
            if pn in seen: continue
            seen.add(pn)
            net = p.get('net') or 'NC'
            gpio = WROOM1_PIN_TO_GPIO.get(pn, '?')
            u1_nets[pn] = (gpio, net)
            print(f"  U1.{pn:2s} ({gpio:13s}) -> {net}")

print("\n=== LIVE PCB1 VERIFIED J_EXP_SIG (1x16) PIN MAP ===")
for c in b['components']:
    if c['designator'] == 'J_EXP_SIG':
        for p in sorted(c['pads'], key=lambda x: int(x['padNumber'])):
            print(f"  J_EXP_SIG.{p['padNumber']:2s} -> {p.get('net')}")

print("\n=== LIVE PCB1 VERIFIED J_I2C (1x4) & J9 (1x4) PIN MAP ===")
for des in ('J_I2C', 'J9', 'CN1B', 'J1', 'J2', 'J3', 'J4'):
    for c in b['components']:
        if c['designator'] == des:
            ps = sorted(c['pads'], key=lambda x: int(x['padNumber']) if str(x['padNumber']).isdigit() else 999)
            print(f"  {des:6s}: " + ", ".join(f"P{p['padNumber']}={p.get('net')}" for p in ps))

print("\n=== KEY MECHANICAL COMPONENT BOUNDING BOXES (mm, origin bottom-left) ===")
mech_refs = ['J1','J2','J3','J4','F1','RV1','PS1','K1','K2','K3','U1','U3','TC1','CN1B','J9','J_I2C','J_EXP_SIG','J_EXP_GND','J_EXP_3V3','SW1','SW2','LED_PWR','LED_R1','LED_R2','LED_R3']
mech_out = {"board_mm": {"width": 170.0, "height": 105.0, "thickness": 1.60, "corner_radius": 3.0},
            "mounting_holes_m3_mm": [{"id":f"H{i+1}","x":x,"y":y,"drill_mm":3.2,"keepout_dia_mm":6.5} for i,(x,y) in enumerate([(5.5,5.5),(164.5,5.5),(5.5,99.5),(164.5,99.5)])],
            "hv_selv_isolation_mm": {"hv_max_x": 49.87, "selv_pour_min_x": 59.44, "recommended_plastic_rib_x": 54.0},
            "antenna_keepout_mm": {"min_x": 109.0, "max_x": 134.0, "min_y": 98.0, "max_y": 105.0},
            "components": {}}
for ref in mech_refs:
    for c in b['components']:
        if c['designator'] == ref:
            bb = c.get('bbox') or {}
            x0, y0, x1, y1 = bb.get('minX',0)*M, bb.get('minY',0)*M, bb.get('maxX',0)*M, bb.get('maxY',0)*M
            cx, cy = (x0+x1)/2, (y0+y1)/2
            mech_out["components"][ref] = {
                "center_mm": [round(cx,2), round(cy,2)],
                "bbox_mm": [round(x0,2), round(y0,2), round(x1,2), round(y1,2)],
                "size_mm": [round(x1-x0,2), round(y1-y0,2)],
                "rotation_deg": c.get('rotation', 0)
            }
            print(f"  {ref:10s}: center=({cx:6.2f},{cy:6.2f}) bbox=[{x0:6.2f}..{x1:6.2f}, {y0:6.2f}..{y1:6.2f}] size={x1-x0:5.2f}x{y1-y0:5.2f} mm")

Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\mechanical').mkdir(parents=True, exist_ok=True)
Path(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\mechanical\pcb_mechanical_coords.json').write_text(json.dumps(mech_out, indent=2), encoding='utf-8')
print("\nWrote mechanical/pcb_mechanical_coords.json")
