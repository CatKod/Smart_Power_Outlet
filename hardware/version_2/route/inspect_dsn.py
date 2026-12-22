import json, shutil, re

r = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\export_dsn_resp2.json', encoding='utf-8').read()
o, _ = json.JSONDecoder().raw_decode(r[r.find('{'):])
art_path = o['result']['artifactPath']
dst = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\board_raw.dsn'
shutil.copyfile(art_path, dst)
print("Copied DSN:", art_path, "->", dst, "keepouts:", o['result'].get('keepouts'))

dsn = open(dst, encoding='utf-8', errors='replace').read()
print("DSN length:", len(dsn))
print("\n--- FIRST 60 LINES ---")
print("\n".join(dsn.splitlines()[:60]))

print("\n--- KEEPOUTS ---")
for m in re.finditer(r'\(keepout\b.*?\)\s*\)', dsn, re.S):
    print(m.group(0)[:300])

print("\n--- CLASSES ---")
for m in re.finditer(r'\(class\b[^\n]*(?:\n[^\n]*){0,6}', dsn):
    print(m.group(0)[:400])

print("\n--- WIRING SECTION ---")
idx = dsn.find('(wiring')
if idx != -1:
    print(dsn[idx:idx+1800])
else:
    print("NO (wiring section found!")
