import urllib.request, re, ssl
ctx = ssl._create_unverified_context()
urls = {
    'USBC_thegioiic': 'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH8RvDlaWwzj2UTxPwGBsUswrhLGbnwD9cVmCVpHsztYTK_t8sxRSkTJMQnfxW4zuSp-5k8rqYNwoDbweVIlSCwvzdui7XVCZ3B765YUgKGeSRdboehz0t9McwrReLe9RQ=',
    'USBC_banlinhkien': 'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFaS-7NNxbz3LdQyyQstLx7tKFGiZkE2m-AqmYkCS43RcwYcGq4h6Rb3j_GH61sjWd3ePmm-rD73F95S26s31kGcEJb-Vap6GuU9DvA0W6QWKi0CCha7Tny-tRb8qcvkpZUi2UZnENcMKnok2YcQNvqMt3tQj8X5iKgh6ge9Q-j',
    'R1K_thegioiic': 'https://www.thegioiic.com/dien-tro-1-kohm-1206-1',
    'R1K_thegioiic_dash': 'https://www.thegioiic.com/dien-tro-1-kohm-1206-1-',
    'R4K7_thegioiic': 'https://www.thegioiic.com/dien-tro-4-7-kohm-1206-1-',
    'R5K1_thegioiic': 'https://www.thegioiic.com/dien-tro-5-1-kohm-1206-1-',
}
for k, u in urls.items():
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'}), timeout=10, context=ctx)
        html = r.read().decode('utf-8','ignore')
        p = re.findall(r'\\"price\\":(\d+)', html)[:2] or re.findall(r'"price"\s*:\s*"?(\d+)"?', html)[:2]
        print(f"OK  {k:20s} | {p} | {r.geturl()}")
    except Exception as e:
        print(f"ERR {k:20s} | {e}")
