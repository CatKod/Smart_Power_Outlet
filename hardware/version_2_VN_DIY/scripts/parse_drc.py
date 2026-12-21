import json, sys

path = sys.argv[1]
txt = open(path, encoding='utf-8', errors='replace').read()
i = txt.find('{\n  "id":')
if i < 0:
    i = txt.find('{')
j = txt.rfind('}') + 1
d = json.loads(txt[i:j])['result']
print("PASSED:", d.get('passed'))
for v in d.get('violations', []):
    print(f"\n=== {v['name']} ({v['count']}) ===")
    for g in v['list']:
        samples = []
        for item in g['list'][:4]:
            o1 = (item.get('obj1') or {}).get('suffix', '')
            o2 = (item.get('obj2') or {}).get('suffix', '')
            samples.append(f"{o1} <-> {o2}" if o2 else o1)
        print(f"  {g['name']}: {g['count']}  |  {'; '.join(samples)}")
