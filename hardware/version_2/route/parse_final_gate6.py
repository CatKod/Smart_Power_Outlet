import json

raw = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\drc_final_gate6.json', encoding='utf-8').read()
o, _ = json.JSONDecoder().raw_decode(raw[raw.find('{'):])
res = o.get('result', {})
print("NATIVE DRC PASSED:", res.get('passed'))
total = 0
for grp in res.get('violations', []):
    for sub in grp.get('list', []):
        items = sub.get('list', [])
        if not items: continue
        etype = items[0].get('errorType')
        eobj = items[0].get('errorObjType')
        total += len(items)
        print(f"  [{etype}] {eobj}: {len(items)}")
        for it in items[:15]:
            o1 = f"{it.get('obj1',{}).get('typeName','')}{it.get('obj1',{}).get('suffix','')}"
            o2 = f"{it.get('obj2',{}).get('typeName','')}{it.get('obj2',{}).get('suffix','')}"
            ex = it.get('explanation', {})
            print(f"     - {it.get('layer')} | {o1} <-> {o2} | pos={it.get('pos')} | {ex.get('str')} {ex.get('param')}")
print("TOTAL NATIVE DRC VIOLATIONS:", total)

print("\n=== PCB CHECK SUMMARY ===")
raw2 = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\pcb_check_gate6.json', encoding='utf-8').read()
o2, _ = json.JSONDecoder().raw_decode(raw2[raw2.find('{'):])
print(json.dumps(o2.get('result', o2), indent=2, ensure_ascii=False)[:2500])
