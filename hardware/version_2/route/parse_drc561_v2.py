import json, re

p = r'C:\Users\kimvi\.gemini\antigravity\brain\db1f88ef-c512-4430-98b7-a42df85a0a29\.system_generated\steps\561\output.txt'
text = open(p, encoding='utf-8', errors='replace').read()
parts = re.split(r'=== (.*?) ===\r?\n', text)
sections = {parts[i]: parts[i+1] for i in range(1, len(parts), 2)}
drc_raw = sections['PCB DRC (HV check)'].strip()
drc, _ = json.JSONDecoder().raw_decode(drc_raw[drc_raw.find('{'):])

for grp in drc['result']['violations']:
    for sub in grp['list']:
        items = sub['list']
        if not items: continue
        etype = items[0].get('errorType')
        eobj = items[0].get('errorObjType')
        print(f"GROUP: [{etype}] {eobj} count={len(items)}")
        if etype != 'Connection Error':
            for it in items[:5]:
                print("  SAMPLE:", json.dumps(it.get('explanation'), ensure_ascii=False))
                print("  RULE:", it.get('ruleName'), it.get('ruleTypeName'))
        else:
            # Check if any HV net is in Connection Error!
            hv_nets = {'$2N38', 'HV_L_FUSED', '$4N277', '$4N290', '$4N303', 'HV_N', 'PE'}
            hv_unconn = [it for it in items if any(f"({n})" in str(it.get('obj1',{}).get('typeName','')) for n in hv_nets)]
            print(f"  HV nets still unconnected in Connection Error: {len(hv_unconn)}")
            for it in hv_unconn:
                print("   HV UNCONN:", it.get('obj1'), it.get('pos'))

print("\n=== HELP: drc-rules-set ===")
print(sections.get('HELP: drc-rules-set', '').strip())
print("\n=== HELP: export-dsn ===")
print(sections.get('HELP: export-dsn', '').strip())
