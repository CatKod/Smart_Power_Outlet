import json

raw = open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\drc_rules_current.json', encoding='utf-8').read()
obj, _ = json.JSONDecoder().raw_decode(raw[raw.find('{'):])
rules = obj['result']['rules']
rules['name'] = 'SmartOutlet_v2_2oz_Custom'
cfg = rules['config']

# 2oz track rules: min 0.203mm (8mil), default 0.254mm (10mil), max 5.0mm (197mil)
tr = cfg['Physics']['Track']
tr['copperThickness1oz']['isSetDefault'] = False
tr['copperThickness1oz']['form']['data']['1']['maxValue'] = 5.0
tr['copperThickness2oz']['isSetDefault'] = True
tr['copperThickness2oz']['form']['data']['1']['minValue'] = 0.2032
tr['copperThickness2oz']['form']['data']['1']['defaultValue'] = 0.254
tr['copperThickness2oz']['form']['data']['1']['maxValue'] = 5.0

# Copper pour clearance >= 0.3048mm (12mil) for 2oz
cz = cfg['Plane']['Copper Zone']['copperRegion']['form']
cz['multiLayerPadModel']['data']['1']['lineClearance'] = 0.3048
cz['singleLayerPadModel']['data']['1']['lineClearance'] = 0.3048

# Ensure Clearance matrix is >= 0.2032mm (8mil) for 2oz JLCPCB safe clearance (keep larger clearances untouched)
if 'Spacing' in cfg:
    for k, v in cfg['Spacing'].items():
        if isinstance(v, dict):
            for sk, sv in v.items():
                if isinstance(sv, dict) and 'form' in sv:
                    mat = sv['form'].get('data', {}).get('1') if isinstance(sv['form'].get('data'), dict) else None
                    # check different matrix layouts
                    if isinstance(sv['form'].get('clearance'), list):
                        for r in range(len(sv['form']['clearance'])):
                            for c in range(len(sv['form']['clearance'][r])):
                                if isinstance(sv['form']['clearance'][r][c], (int, float)) and sv['form']['clearance'][r][c] < 0.2032:
                                    sv['form']['clearance'][r][c] = 0.2032

out = {'name': rules['name'], 'config': cfg}
open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2\route\drc_rules_2oz.json', 'w', encoding='utf-8').write(json.dumps(out, indent=2))
print("Wrote route/drc_rules_2oz.json")
