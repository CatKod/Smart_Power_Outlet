import re
dsn = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\board.dsn', encoding='utf-8').read()

# Check all padstack sizes and component placements for U1, TC1, D_ESD, J_EXP
print("=== KEEPOUTS IN board.dsn ===")
for m in re.finditer(r'\((?:wire_)?keepout\b[^\n]+', dsn):
    print(" ", m.group(0)[:140])

print("\n=== PLACEMENT OF U1, TC1, D_ESD, U9, J_EXP ===")
for m in re.finditer(r'\(place\s+(U1|TC1|D_ESD|U9|J_EXP_\w+|C11)\s+[^\)]+\)', dsn):
    print(" ", m.group(0))

print("\n=== CHECK CLASS RULES SAMPLE ===")
for m in re.finditer(r'\(class\s+(\+5V|\+3V3|GND|USB_VBUS|USB_DP|I2C_SDA)\b.*?\)\s*\)', dsn, re.S):
    print(" ", m.group(0).replace('\n', ' '))
