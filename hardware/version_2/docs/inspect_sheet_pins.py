import json, subprocess, sys

EASYEDA = r"C:\Users\kimvi\.local\bin\easyeda.exe"
doc = sys.argv[1]
p = subprocess.run([EASYEDA, "sch", "list", "--doc", doc, "--include-pins"], capture_output=True, text=True, encoding="utf-8", errors="replace")
d = json.loads(p.stdout[p.stdout.find("{"):])
for c in sorted(d["result"]["components"], key=lambda x: str(x.get("designator") or "")):
    if c.get("componentType") in ("sheet", "netflag", "netport"):
        continue
    des = c.get("designator") or ""
    if not des:
        continue
    pins = [(pn["pinNumber"], pn["pinName"], pn["x"], pn["y"]) for pn in (c.get("pins") or [])]
    print(f"{des:10s} @ ({c['x']},{c['y']}) rot={c['rotation']} -> {pins}")
