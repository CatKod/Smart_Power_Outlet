import urllib.request, re, json, ssl

ctx = ssl._create_unverified_context()

extra = {
    "SS14_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF2NpEa6Yw_F5Qq06EbC-ysnifIA7WOacuOUDP6NZOTo_L40zDd2GwA2k4jP310307Rpm606GzHzCaIgg3BznXEH_ZXHI3DsnuCLzXfiu8XVn1qqQe_V5zXRM2qe3qZ_afP-SOOD7VsayQzA9IkqGtYbA==",
    "SS14_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHKIxDxhZo6lUtq3HgbSWnlm1XfZylMmZHQa5FHbfqGEn62X1rFgztclj4URBGJa6Qig_YkHZ8a-s3F0yQP-in7lNb5ZUNZjwNrXlmiy4Xh7qBWWfzHsk6NTdM_pD4xeVf5sRoBbH9z92uJIr1HoojieQPg4IXI2-VcotOeVcOO7Gv6XYjWzGX9T-Efr7sqcTqGKYez",
    "R1K_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG9aFKQbTBn23dBfmhOKcKI_enklF2d-p62fTcHqZcFOh6ElgSQrAhoEnsLpBBF3bSeqcI9kxGCk3VSksQfp9nhUQxgRwkQRDOD98iObVCSJH9VN_LsNTaxBccgOOlHP_3XacibYrMuOUcFltzMKw==",
    "R10K_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFk5VNr7n1qFDfkeXTFICfyiWsUE4Fshm9hNfIUoh26ACWvy4qRliim4xkGHXIb8BtAeUZ4mygvth8ueu6t9_J9wN0OLchYI7KyarG-8Ze13grrS9ID72YUITCZQiGlqaQuOQDGQMDot6ohj5KhlQ==",
    "C1206_banlinhkien1": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF93cOg1k_4_61XTJ-QqHlLIclZpbAvWxXKbMGqJifV8_p64VnwlgQMjG5afFEUrGa0nY-mFa3CrxuBYnmNOPq5bb2wswoj-9GOtgmRXh3TugjYLbxsPo7ZkrPPWQ8S1jOh_ciumfs6p29NQt-LR9YUbwxPjvU=",
    "C1206_banlinhkien2": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQErOKwXp_HC5oFtPKNn-JiKYQMKVFSf43D2tcufoKB_BOiG_hxhBxp0n5EVakNLx2dShe5I2Vcs8-Mb0zztHiH9mzUwK6Vhz0k1FADI93YeCCcG79oL7oPl0oeY44vg46MQpTZMD3Nnwco0t6TSqKh272B66A=="
}

prev = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\vn_links_resolved.json', encoding='utf-8'))

tg_urls = [
    ("ESP32_thegioiic", prev["ESP32_thegioiic"]["url"]),
    ("HLK5M05_thegioiic", "https://www.thegioiic.com/hlk-5m05-chuyen-doi-ac-dc-220-5v-5w-hi-link"),
    ("G5LE14_thegioiic", prev["G5LE14_thegioiic"]["url"]),
    ("PC817_thegioiic", prev["PC817_thegioiic"]["url"]),
    ("AMS1117_thegioiic", prev["AMS1117_thegioiic"]["url"]),
    ("CH340C_thegioiic", prev["CH340C_thegioiic"]["url"]),
    ("KF301_3P_thegioiic", prev["KF301_3P_thegioiic"]["url"]),
    ("KF301_4P_thegioiic", prev["KF301_4P_thegioiic"]["url"]),
    ("KF2EDG_4P_thegioiic", prev["KF2EDG_4P_thegioiic"]["url"]),
    ("BLXA_thegioiic", prev["BLXA_thegioiic"]["url"]),
    ("FUSE10A_thegioiic", prev["FUSE10A_thegioiic"]["url"]),
    ("S8050_thegioiic", prev["S8050_thegioiic"]["url"]),
    ("C10uF_1206_thegioiic", prev["C10uF_1206_thegioiic"]["url"]),
    ("C100nF_1206_thegioiic", prev["C100nF_1206_thegioiic"]["url"]),
    ("MOV14D471K_thegioiic", prev["MOV14D471K_thegioiic"]["url"]),
    ("HDR1x40_thegioiic", prev["HDR1x40_thegioiic"]["url"]),
    ("LED1206_thegioiic", prev["LED1206_thegioiic"]["url"]),
    ("R10K_1206_thegioiic", prev["R10K_1206_thegioiic"]["url"]),
    ("R22R_1206_thegioiic", prev["R22R_1206_thegioiic"]["url"]),
    ("R330R_1206_thegioiic", prev["R330R_1206_thegioiic"]["url"]),
    ("SW_3x4_thegioiic", prev["SW_3x4_thegioiic"]["url"]),
] + list(extra.items())

res = {}
for k, u in tg_urls:
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            fu = resp.geturl()
            html = resp.read().decode('utf-8', errors='ignore')
        # Thegioiic RSC / JSON escaped price patterns: \"price\":172000 or \"sell_price\":... or price_vat
        p_rsc = re.findall(r'\\"(?:price|sell_price|retail_price|final_price|origin_price|min_price|unit_price)\\"\s*:\s*(\d+(?:\.\d+)?)', html)
        p_json = re.findall(r'"(?:price|sell_price|retail_price|final_price|origin_price|min_price)"\s*:\s*"?(\d+(?:[.,]\d+)?)"?', html)
        p_vnd = re.findall(r'([0-9]{1,3}(?:[.,][0-9]{3})+)\s*(?:đ|₫|VND)', html)
        res[k] = {"url": fu, "p_rsc": p_rsc[:6], "p_json": p_json[:6], "p_vnd": p_vnd[:4]}
        print(f"{k:22s} | rsc={p_rsc[:3]} | json={p_json[:3]} | vnd={p_vnd[:2]} | {fu}")
    except Exception as e:
        res[k] = {"err": str(e)}
        print(f"ERR {k}: {e}")

open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\vn_prices_all.json', 'w', encoding='utf-8').write(json.dumps(res, indent=2, ensure_ascii=False))
