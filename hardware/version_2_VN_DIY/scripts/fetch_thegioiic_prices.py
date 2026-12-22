import urllib.request, re, json, ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

extra_urls = {
    "R4K7_1206_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHd0qdLUip-SGK9z3FLPrq_9LETWqZMDwLcYNA-G16y9d2MxAUlxTew7WlGE9toaNflXUwZo73p-WsWQYz4c4JzxgfF-Ej9QjMxjx5Vjp3TG5q7mcCH636JuNuKNEdtuB734RSLyHAEtcciAzMvSw==",
    "R1K_1206_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFjzRS7vxmjRw6e2Pe43BOTltIlRdW8S_y5u5rNGkZCA1njRgui_yKBXBBQxpofY5uWid2qGlF4KaWTR5N3OzxCa2zwed4SgbA3L7jILQfxZ4lsAIwxs1q9qsee0Lqfcd7pZWVGYBg==",
    "TC1_linhkienchatluong": "https://linhkienchatluong.vn/urlcong-usb/cong-usb-type-c-31-chan-dan-16p-smd-4-chot-cam-thang-10-chiec_sp1826_ct14999.aspx",
    "HLK5M05_thegioiic": "https://www.thegioiic.com/hlk-5m05-chuyen-doi-ac-dc-220-5v-5w-hi-link"
}

prev = json.load(open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\vn_links_resolved.json', encoding='utf-8'))

def fetch_price(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
        final_url = resp.geturl()
        html = resp.read(300000).decode('utf-8', errors='ignore')
    m_t = re.search(r'<title[^>]*>(.*?)</title>', html, re.S|re.I)
    title = re.sub(r'\s+', ' ', m_t.group(1)).strip() if m_t else ''
    # Search structured price fields on thegioiic / banlinhkien / linhkienchatluong
    found = []
    for pat in [
        r'unit_price["\']?\s*[:=]\s*["\']?([0-9]+)',
        r'data-price=["\']([0-9.,]+)["\']',
        r'price["\']?\s*[:=]\s*["\']?([0-9]{2,7})',
        r'([0-9]{1,3}(?:[.,][0-9]{3})+)\s*(?:₫|đ|VNĐ|VND)',
        r'([0-9]{2,6})\s*(?:₫|đ)\b'
    ]:
        ms = re.findall(pat, html, re.I)
        if ms:
            found.append((pat[:18], ms[:4]))
    return final_url, title[:90], found

all_check = {}
for k, v in prev.items():
    if 'url' in v and not v.get('prices'):
        all_check[k] = v['url']
all_check.update(extra_urls)

out = {}
for k, u in all_check.items():
    try:
        fu, t, fp = fetch_price(u)
        out[k] = {"url": fu, "title": t, "price_hits": fp}
        print(f"OK {k:22s} | {fp[:2]} | {fu}")
    except Exception as e:
        out[k] = {"err": str(e)}
        print(f"ERR {k}: {e}")

open(r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\vn_prices_extra.json', 'w', encoding='utf-8').write(json.dumps(out, indent=2, ensure_ascii=False))
