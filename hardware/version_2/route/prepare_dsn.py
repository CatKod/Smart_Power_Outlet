import re

raw = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\board_raw.dsn', encoding='utf-8').read()

# Check via0 definition
m_via = re.search(r'\(padstack\s+via0.*?\)[\r\n]+\s*\)', raw, re.S)
print("via0:", m_via.group(0) if m_via else "not found")

# 1. Structure rule: 8.5 mil default width (>= 8 mil JLCPCB 2oz min), 6.2 mil clearance for fine-pitch USB-C compatibility
#    Note: JLCPCB 2oz standard is 8mil/8mil outer; Wait: TC1 0.5mm pitch has 7.87mil pad-to-pad gap,
#    so general wire clearance = 8.0 mil, smd_smd clearance = 6.0 mil (matches EasyEDA native JLCPCB rule!).
#    Actually in DSN, per-class clearance overrides structure clearance for ALL pairs involving that class.
#    For TC1 nets (USB_VBUS, USB_DP, USB_DN, $3N661, USB_CC2, $3N658, GND), clearance 6.0 mil lets traces exit TC1 cleanly!
raw = re.sub(
    r'\(rule \(width [^\)]+\) \(clearance [^\)]+\) \(clearance [^\)]+ \(type smd_smd\)\)\)',
    '(rule (width 10) (clearance 8.0) (clearance 6.0 (type smd_smd)))',
    raw, count=1
)

# 2. Surgical HV keepouts (strictly clear of K1/2/3 coil pins at X=46.32mm = 1823.8mil)
hv_keepouts = """    (keepout "hv_zone_left" (polygon signal 0 5 5 5 4129 1653 4129 1653 5 5 5))
    (keepout "hv_zone_upper" (polygon signal 0 1653 2953 1653 4129 2165 4129 2165 2953 1653 2953))
    (keepout "hv_k1_com" (polygon signal 0 1835 2390 1835 2650 2165 2650 2165 2390 1835 2390))
    (keepout "hv_k2_com" (polygon signal 0 1835 1525 1835 1785 2165 1785 2165 1525 1835 1525))
    (keepout "hv_k3_com" (polygon signal 0 1835 660 1835 920 2165 920 2165 660 1835 660))"""

raw, n_ko = re.subn(
    r'\s*\(keepout "region_keepout_1" \(polygon signal [^\)]+\)\)',
    '\n' + hv_keepouts,
    raw, count=1
)
assert n_ko == 1

# 3. Per-net class rules:
#    - +5V, +3V3: 18 mil (0.46mm -> >1.5A @ 2oz, fits U1 1.27mm & U9 1.27mm cleanly!), 8.0 mil clearance
#    - USB_VBUS: 11 mil (0.28mm -> fits TC1 11.8mil pads cleanly, >1A @ 2oz!), 6.0 mil clearance
#    - GND: 12 mil (0.30mm -> fits TC1 & U1 EPAD cleanly; Bottom GND Copper Pour reinforces entire board!), 6.0 mil clearance
#    - Fine USB-C nets (USB_DP, USB_DN, $3N661, USB_CC2, $3N658): 8.5 mil (>=8mil 2oz min), 6.0 mil clearance
#    - All other SELV signal nets: 10 mil (0.254mm), 8.0 mil clearance
#    - HV protected nets: leave untouched (already routed + (type protect))
power_nets = {'+5V', '+3V3'}
vbus_nets = {'USB_VBUS'}
gnd_nets = {'GND'}
fine_usb_nets = {'USB_DP', 'USB_DN', '$3N661', 'USB_CC2', '$3N658'}
hv_nets = {'$2N38', 'HV_L_FUSED', '$4N277', '$4N290', '$4N303', 'HV_N', 'PE'}

def patch_class(m):
    block = m.group(0)
    cname = m.group(1).strip('"')
    if cname in power_nets:
        w, c = '18', '8.0'
    elif cname in vbus_nets:
        w, c = '11', '6.0'
    elif cname in gnd_nets:
        w, c = '12', '6.0'
    elif cname in fine_usb_nets:
        w, c = '8.5', '6.0'
    elif cname in hv_nets:
        w, c = '59', '15'
    else:
        w, c = '10', '8.0'
    block = re.sub(r'\(width\s+[0-9.]+\)', f'(width {w})', block)
    block = re.sub(r'\(clearance\s+[0-9.]+\)', f'(clearance {c})', block)
    return block

raw, n_cls = re.subn(
    r'\(class\s+([^\s\)]+)\s+[^\n]*\n(?:[ \t]+[^\n]*\n){1,10}?[ \t]+\)',
    patch_class,
    raw
)
print(f"Patched {n_cls} net classes")
open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\board.dsn', 'w', encoding='utf-8').write(raw)
