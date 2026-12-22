import json, subprocess

EASYEDA = r"C:\Users\kimvi\.local\bin\easyeda.exe"
doc = "d2bbca3a0eaea884"

def call(args):
    p = subprocess.run([EASYEDA] + args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    i = (p.stdout or "").find("{")
    return json.loads(p.stdout[i:]) if i >= 0 else {"ok": False, "raw": (p.stdout or "")[:200]}

for ch, y_new in [(1, 725), (2, 545), (3, 365)]:
    led = f"LED_R{ch}"
    call(["sch", "disconnect", "--doc", doc, "--pin", f"{led}:1"])
    call(["sch", "disconnect", "--doc", doc, "--pin", f"{led}:2"])
    lst = call(["sch", "list", "--doc", doc])
    pid = next((c["primitiveId"] for c in lst["result"]["components"] if c.get("designator") == led), None)
    m = call(["sch", "modify", "--doc", doc, "--id", pid, "--x", "700", "--y", str(y_new)])
    c1 = call(["sch", "connect", "--doc", doc, "--pin", f"{led}:1", "--kind", "net_label", "--net", f"RLY{ch}_COIL_N", "--offset", "20"])
    c2 = call(["sch", "connect", "--doc", doc, "--pin", f"{led}:2", "--kind", "net_label", "--net", f"LED_R{ch}_A", "--offset", "20"])
    print(f"{led} -> y={y_new}: move={m.get('ok')} p1={c1.get('ok')} p2={c2.get('ok')}")

sv = call(["sch", "save", "--doc", doc])
print("SAVE RELAY_3CH:", sv.get("ok"))
