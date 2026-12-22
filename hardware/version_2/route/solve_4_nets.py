import json, subprocess, os

EXE = r'C:\Users\kimvi\.local\bin\easyeda.exe'
DOC = '4a4f36dcaad0929a'
DIR = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route'

def run(args):
    p = subprocess.run([EXE] + args, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

def dump_board(path):
    rc, out, err = run(['pcb', 'dump', '--doc', DOC, '--include-copper'])
    o, _ = json.JSONDecoder().raw_decode(out[out.find('{'):])
    open(path, 'w', encoding='utf-8').write(json.dumps(o))
    return o

bpath = os.path.join(DIR, 'pcb1_solve.json')
b = dump_board(bpath)

# Discover exact pad numbers for our 4 nets
res = b.get('result', b)
sample_pad = res['components'][0]['pads'][0]
print("Pad keys:", list(sample_pad.keys()))

tasks = [
    ("RELAY1_CTRL", "U1.4", "R_OP1.1"),
    ("RELAY2_CTRL", "U1.5", "R_OP2.1"),
    ("PZEM_UART_TX", "U1.10", "R3.1"),
    ("PZEM_UART_RX", "U1.11", "R5.1"),
]

for net, frm, to in tasks:
    dump_board(bpath)
    req = {
        "schemaVersion": 1,
        "units": "mil",
        "net": net,
        "layer": 2,
        "widthMil": 10,
        "from": frm,
        "to": to,
        "maxVias": 2,
        "stepMil": 15,
        "maxDetourMil": 3000,
        "maxStates": 250000
    }
    req_path = os.path.join(DIR, f"req_{net}.json")
    out_path = os.path.join(DIR, f"plan_{net}.json")
    open(req_path, 'w', encoding='utf-8').write(json.dumps(req, indent=2))
    rc, out, err = run(['pcb', 'route', 'solve', '--board', bpath, '--from', req_path, '--out', out_path])
    print(f"SOLVE {net} ({frm}->{to}): rc={rc}")
    if os.path.exists(out_path):
        plan = json.load(open(out_path, encoding='utf-8'))
        status = plan.get('status') or plan.get('verdict') or plan.get('ok')
        print("  plan keys:", list(plan.keys()), "status:", status)
        cand = plan.get('candidate') or plan
        legs = cand.get('legs')
        vias = cand.get('vias', [])
        pts = cand.get('points')
        if legs:
            for v in vias:
                vrc, vout, _ = run(['pcb', 'via', '--doc', DOC, '--net', net,
                                    '--x', str(v['x']), '--y', str(v['y']),
                                    '--hole', str(v.get('drillMil', 12)), '--diameter', str(v.get('diameterMil', 24))])
                print(f"    via ({v['x']},{v['y']}) rc={vrc}")
            for leg in legs:
                lay = 1 if str(leg['layer']).upper() in ('1','TOP') else 2
                lpts = leg['points']
                for i in range(len(lpts)-1):
                    x1, y1 = lpts[i]['x'], lpts[i]['y']
                    x2, y2 = lpts[i+1]['x'], lpts[i+1]['y']
                    trc, _, _ = run(['pcb', 'track', '--doc', DOC, '--net', net, '--layer', str(lay), '--width', '10',
                                     '--x1', str(x1), '--y1', str(y1), '--x2', str(x2), '--y2', str(y2)])
                print(f"    leg layer={lay} segs={len(lpts)-1}")
        elif pts:
            lay = 1 if str(cand.get('layer', 2)).upper() in ('1','TOP') else 2
            for i in range(len(pts)-1):
                x1, y1 = pts[i]['x'], pts[i]['y']
                x2, y2 = pts[i+1]['x'], pts[i+1]['y']
                run(['pcb', 'track', '--doc', DOC, '--net', net, '--layer', str(lay), '--width', '10',
                     '--x1', str(x1), '--y1', str(y1), '--x2', str(x2), '--y2', str(y2)])
            print(f"    single layer={lay} segs={len(pts)-1}")
        else:
            print("  NO PATH:", json.dumps(plan)[:500])
    else:
        print("  STDERR:", err[:400], "STDOUT:", out[:400])
