import json

raw = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\drc_after_ses.json', encoding='utf-8').read()
o, _ = json.JSONDecoder().raw_decode(raw[raw.find('{'):])
for grp in o['result']['violations']:
    for sub in grp['list']:
        for it in sub['list']:
            etype = it.get('errorType')
            if etype != 'Connection Error' or not ('(GND)' in str(it.get('obj1',{}).get('typeName',''))):
                print(f"[{etype}] layer={it.get('layer')} objs={it.get('objs')} obj1={it.get('obj1')} obj2={it.get('obj2')} pos={it.get('pos')}")
