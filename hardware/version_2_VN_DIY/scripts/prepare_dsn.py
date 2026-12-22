import re

raw = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\board_raw.dsn', encoding='utf-8').read()

# Strip all (plane ...) copper pour polygons so FreeRouting routes cleanly on open layers
def strip_sexpr(text, tag):
    out = []
    i = 0
    n = len(text)
    removed = 0
    pat = f'({tag} '
    while i < n:
        idx = text.find(pat, i)
        if idx < 0:
            out.append(text[i:])
            break
        out.append(text[i:idx])
        depth = 0
        j = idx
        while j < n:
            if text[j] == '(':
                depth += 1
            elif text[j] == ')':
                depth -= 1
                if depth == 0:
                    j += 1
                    break
            j += 1
        removed += 1
        i = j
    return ''.join(out), removed

raw, n_planes = strip_sexpr(raw, 'plane')
print(f"Stripped {n_planes} filled (plane ...) blocks -> size now {len(raw)} bytes")

raw = re.sub(
    r'\(rule \(width [^\)]+\) \(clearance [^\)]+\) \(clearance [^\)]+ \(type smd_smd\)\)\)',
    '(rule (width 10) (clearance 8.0) (clearance 6.0 (type smd_smd)))',
    raw, count=1
)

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
print("Replaced keepout blocks:", n_ko)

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
open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\board.dsn', 'w', encoding='utf-8').write(raw)
print("Wrote clean board.dsn")
