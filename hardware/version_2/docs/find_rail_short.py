import json, pathlib, subprocess

EASYEDA = r"C:\Users\kimvi\.local\bin\easyeda.exe"
sheets = [
    ("POWER_SUPPLY", "bb0f859a2f4ff512"),
    ("COMM_AND_I2C", "d57a17365c4242e4"),
    ("RELAY_3CH",    "d2bbca3a0eaea884"),
    ("MCU_ESP32S3",  "7688e5268dd3ee50"),
]

def segs_of(w):
    # w["line"] can be flat [x1,y1,x2,y2,...] or nested
    line = w.get("line") or []
    pts = []
    if line and isinstance(line[0], (int, float)):
        pts = [(line[i], line[i+1]) for i in range(0, len(line)-1, 2)]
    return pts

def pt_on_seg(px, py, x1, y1, x2, y2, eps=0.5):
    return (min(x1,x2)-eps <= px <= max(x1,x2)+eps) and (min(y1,y2)-eps <= py <= max(y1,y2)+eps) and (
        abs((x2-x1)*(py-y1) - (y2-y1)*(px-x1)) <= eps * (abs(x2-x1)+abs(y2-y1)+1)
    )

for name, doc in sheets:
    p = subprocess.run([EASYEDA, "sch", "list", "--doc", doc, "--include-pins"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    d = json.loads(p.stdout[p.stdout.find("{"):])
    comps = d["result"]["components"]
    wires = d["result"].get("wires") or []
    # Collect all netflags
    flags = [(c.get("net",""), c["x"], c["y"]) for c in comps if c.get("componentType") == "netflag"]
    # Check if two DIFFERENT netflag names sit on the SAME wire!
    by_wire = {}
    for w in wires:
        wid = w.get("primitiveId") or w.get("id")
        pts = segs_of(w)
        wnet = w.get("net", "")
        hits = []
        for fn, fx, fy in flags:
            for i in range(len(pts)-1):
                if pt_on_seg(fx, fy, pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1]):
                    hits.append((fn, fx, fy))
                    break
        uniq = sorted(set(h[0] for h in hits if h[0]))
        if len(uniq) > 1:
            print(f"SHORT ON {name} wire={wid} (net={wnet}): flags={uniq} coords={hits}")
    # Also check if any two real component pins of different rails share a wire endpoint directly
    # Check two wires of DIFFERENT nets sharing a point!
    w_info = [(w.get("net",""), segs_of(w)) for w in wires if w.get("net","") in ("+3V3","+5V","GND","USB_VBUS")]
    for i in range(len(w_info)):
        n1, p1 = w_info[i]
        for j in range(i+1, len(w_info)):
            n2, p2 = w_info[j]
            if n1 == n2:
                continue
            for (ax, ay) in p1:
                for k in range(len(p2)-1):
                    if pt_on_seg(ax, ay, p2[k][0], p2[k][1], p2[k+1][0], p2[k+1][1]):
                        print(f"CROSS-TOUCH ON {name}: {n1} ({ax},{ay}) touches {n2} seg {p2[k]}->{p2[k+1]}")
                        break
    print(f"Checked {name}: {len(wires)} wires, {len(flags)} netflags")
