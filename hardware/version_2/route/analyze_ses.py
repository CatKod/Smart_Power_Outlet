import re

dsn = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\board.dsn', encoding='utf-8').read()
ses = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\board.ses', encoding='utf-8').read()

# Count wires/vias per net in SES
net_blocks = re.findall(r'\(net\s+([^\s\)]+)\s*(.*?)(?=\n\s*\(net\s|\n\s*\)\s*\n\s*\)\s*$)', ses, re.S)
ses_wires = {}
for name, body in net_blocks:
    ses_wires[name.strip('"')] = (len(re.findall(r'\(wire\b', body)), len(re.findall(r'\(via\b', body)))

# Compare against DSN nets
net_section = dsn[dsn.find('(network'):dsn.find('(wiring')]
dsn_nets = re.findall(r'\(net\s+([^\s\)]+)\s*\n\s*\(pins\s+([^\)]+)\)', net_section)

print(f"DSN nets: {len(dsn_nets)}, SES nets with blocks: {len(ses_wires)}")
missing = []
for name, pins in dsn_nets:
    n = name.strip('"')
    p_list = pins.split()
    w, v = ses_wires.get(n, (0, 0))
    if w == 0:
        missing.append((n, len(p_list), p_list[:8]))
    elif len(p_list) > 3:
        print(f"  MULTI-PIN: {n:16s} pins={len(p_list):2d} wires={w:3d} vias={v:2d}")

print(f"\nCOMPLETELY UNROUTED NETS ({len(missing)}):")
for n, cnt, sample in missing:
    print(f"  {n:18s} ({cnt} pins): {' '.join(sample)}")
