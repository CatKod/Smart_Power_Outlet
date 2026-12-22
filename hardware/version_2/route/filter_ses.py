import re

ses = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\board.ses', encoding='utf-8').read()
hv_nets = {'$2N38', 'HV_L_FUSED', '$4N277', '$4N290', '$4N303', 'HV_N', 'PE'}

# Parse balanced s-expressions for (net ...) inside (network_out ...)
idx = ses.find('(network_out')
assert idx != -1

def remove_hv_nets(text):
    out = []
    i = 0
    n = len(text)
    removed = []
    kept = 0
    while i < n:
        m = re.search(r'\(net\s+([^\s\)]+)', text[i:])
        if not m:
            out.append(text[i:])
            break
        start = i + m.start()
        net_name = m.group(1).strip('"')
        # find matching ')'
        depth = 0
        j = start
        while j < n:
            if text[j] == '(':
                depth += 1
            elif text[j] == ')':
                depth -= 1
                if depth == 0:
                    j += 1
                    break
            j += 1
        out.append(text[i:start])
        if net_name in hv_nets:
            removed.append(net_name)
        else:
            out.append(text[start:j])
            kept += 1
        i = j
    return ''.join(out), removed, kept

clean_ses, removed, kept = remove_hv_nets(ses)
print(f"Removed HV nets from SES ({len(removed)}): {removed}")
print(f"Kept SELV nets in SES: {kept}")

# Verify min X of all SELV wires/vias in clean_ses (resolution in SES!)
m_res = re.search(r'\(resolution\s+mil\s+(\d+)\)', clean_ses)
scale = int(m_res.group(1)) if m_res else 1000
print("SES resolution: mil /", scale)

min_x_mm = 9999
leftmost = []
for m in re.finditer(r'\(path\s+(TopLayer|BottomLayer)\s+(\d+)\s+([^\)]+)\)', clean_ses):
    layer = m.group(1)
    coords = [int(x) for x in m.group(3).split()]
    for k in range(0, len(coords)-1, 2):
        xm = (coords[k] / scale) / 39.37007874
        ym = (coords[k+1] / scale) / 39.37007874
        if xm < min_x_mm:
            min_x_mm = xm
        if xm < 45.5:
            leftmost.append((xm, ym, layer))

print(f"Min X of all SELV wires in SES: {min_x_mm:.2f} mm")
print(f"Points with X < 45.5 mm: {len(leftmost)}", leftmost[:10])

out_path = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\board_selv_only.ses'
open(out_path, 'w', encoding='utf-8').write(clean_ses)
print("Wrote:", out_path)
