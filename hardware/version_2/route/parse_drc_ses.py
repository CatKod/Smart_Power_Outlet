import json
raw = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\drc_after_ses.json', encoding='utf-8').read()
o, _ = json.JSONDecoder().raw_decode(raw[raw.find('{'):])
res = o.get('result', {})
print("DRC passed:", res.get('passed'))
total_err = 0
for grp in res.get('violations', []):
    for sub in grp.get('list', []):
        items = sub.get('list', [])
        if not items: continue
        etype = items[0].get('errorType')
        eobj = items[0].get('errorObjType')
        total_err += len(items)
        print(f"  [{etype}] {eobj}: {len(items)}")
        for it in items[:8]:
            o1 = f"{it.get('obj1',{}).get('typeName','')}{it.get('obj1',{}).get('suffix','')}"
            o2 = f"{it.get('obj2',{}).get('typeName','')}{it.get('obj2',{}).get('suffix','')}"
            ex = it.get('explanation', {})
            print(f"     - {it.get('layer')} | {o1} <-> {o2} | {ex.get('str')} {ex.get('param')}")
print("TOTAL DRC ITEMS:", total_err)
