import json, re

p = r'C:\Users\kimvi\.gemini\antigravity\brain\db1f88ef-c512-4430-98b7-a42df85a0a29\.system_generated\steps\561\output.txt'
text = open(p, encoding='utf-8', errors='replace').read()

parts = re.split(r'=== (.*?) ===\r?\n', text)
sections = {}
for i in range(1, len(parts), 2):
    sections[parts[i]] = parts[i+1]

drc_raw = sections.get('PCB DRC (HV check)', '').strip()
drc, _ = json.JSONDecoder().raw_decode(drc_raw[drc_raw.find('{'):])
print("=== DRC SUMMARY ===")
for grp in drc.get('result', {}).get('violations', []):
    for sub in grp.get('list', []):
        items = sub.get('list', [])
        if not items: continue
        etype = items[0].get('errorType')
        eobj = items[0].get('errorObjType')
        print(f"  [{etype}] {eobj}: {len(items)}")
        if 'Unconnected' not in str(etype) and 'Incomplete' not in str(etype) and 'Ratline' not in str(etype) and 'Open' not in str(etype):
            for it in items[:30]:
                ex = it.get('explanation', {}).get('errData', {})
                print(f"     - layer={it.get('layer')} obj1={it.get('obj1',{}).get('typeName')}{it.get('obj1',{}).get('suffix')} obj2={it.get('obj2',{}).get('typeName')}{it.get('obj2',{}).get('suffix')} dist={ex.get('minDistance')} clr={ex.get('clearance')} pos={it.get('pos')}")

for k in ['HELP: drc-rules-set', 'HELP: export-dsn', 'HELP: import-autoroute', 'HELP: pour', 'HELP: fill']:
    print(f"\n=== {k} ===")
    print(sections.get(k, '').strip()[:1500])
