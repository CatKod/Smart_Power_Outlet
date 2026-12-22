import re

raw = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\board_raw.dsn', encoding='utf-8').read()

# List all nets in (network ...)
net_section = raw[raw.find('(network'):raw.find('(wiring')]
nets = re.findall(r'\(net\s+([^\s\)]+)\s*\n\s*\(pins\s+([^\)]+)\)', net_section)
print(f"Total nets in DSN: {len(nets)}")
for name, pins in nets:
    if any(k in name.upper() for k in ['5V','3V3','GND','VBUS','HV','PE','USB','I2C','RELAY','$2N','$3N']):
        print(f"  {name:20s} : {pins.strip()[:100]}")
