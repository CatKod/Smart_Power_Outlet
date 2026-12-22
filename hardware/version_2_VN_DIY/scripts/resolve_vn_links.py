import urllib.request, re, json, ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

urls = {
    "ESP32_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQF7e5ALiJmtiDIWHw1TLH8KNhZ9fXOwUyYX-q2YI9t8RJri1ruXMA71Gdu62A1D8g_VZ-sME4W3eS4n3zjcPWKfIUuuyesYaMi_uFDQKLS_D7aCuu90MMGVKpQ8eKSwQcFz2N9cUdBcGA31t6rHaG-HAgjotVztBPMYJeR1XuaAnjN8P05E4arIoZcBAMReX9IIuKMryhTUAw==",
    "ESP32_hshop": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEqRvKrI_tCN1bU6kr7kUIVBeGXEcMGGTYh0SjeguCjKuPc706z0z55rENUuZCUtwE5z07du_SYROuidmRcwmj54L2KJWXczKQsIPIdDdIx-Q==",
    "G5LE14_icdayroi": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGEgcBHUIhdO_H4P40xtBK-XnnBSWyMI_LxT16id7fZyel02Gob5PU4MHltZH740BccHqvHANA-bdxT9rsiTLLYZ2-EKuv7BJhGSoETDtyZGIkHxEiTyTlycWX7-j0Fv0goSByK",
    "G5LE14_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFcQ122Fy2Mr4ou4x5vvpf-1Q7p-GAjP_n0V6CzNpUYuDTfWZdrx0_921xVSfbSH7-PnWTPrs7eSpE4Dg9o8rKepiLZqCmKSSYDvx1IJ79K1Ng6QM6hHeav2E6Udmy4m9X1I96GHxyi0pZq5YpKavHDIfRwfmhAKA==",
    "PC817_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEQc0yanvS-R0WDY9L9e5YCwXZBoH3fNGPNAyEkwbd2lwHgUYZRR3ez09IXfBr675WiK8p02n66jVTygHqrkuAdVc81UkWtEInVoOcNJG8GhAwf1SCdGGJ_ywocgBbpi8rWetPmu84eA2X4NCrgLFK4mxAKtg-uN_g=",
    "PC817_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHqGV2OYEDTV_Hn0-4PPMKfmxr2NUZ-VgG_3OWgl6p3dxj2YECHNdXIkTNIBedgDAJ8ZcpzKzIzhqYYFEVPVqS_tRTlR7yk0ksD0mnpscKvJDrsO1-ujZJg0tbSNkI2H2TOtT2SsNzHcWRlHkTOxl-XZBvzbhUbma6ZRdJlxsxK5U1kYnr6qrMbqyvJMq_P",
    "AMS1117_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG2tmrZ0UxDYCxgg-13cenAPcjomeUy0f1LAtzbDWS0jEDHhAb7gP_BwJyTSeS-rBf16d5rDGzFGaJNJufY1uaNS_sRXUPMBE7YjBBUvNe8R7IwIWbuJSWLue3ni3LglS0HZgCUl6xCG0E3cjQ17w==",
    "AMS1117_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGIP3XuC7mMQH_Fsxyut_IrSkZSJ4PjO7tfi12fkZyuOiBR-6dIFfTO43cU3NS8aqr2dH0vKIOmkl3NF9pv64YwRDMr6o4vhM6UH3AF_6dgktT2UhyXgnWx4gLNO3wrhqC_K59yN8R6s9euDo7pgbaNWtOjfWQ=",
    "CH340C_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFP0GcN92wC1m3-OQDgBpDI8Z2EnGPuC94ZdULxGbZ185meoXlSTQ2OC_HvIE6WNGMbUUQUjXpITEqXOBgo-8AfNdqhU4-gLZZ18PUwlDkHi4u23Fl--tUoL8U4TZ2FWhZU-tHkZhGPplG72fh2ri33lHBFajrV",
    "KF301_3P_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEY1GqpP_9OJOLXpVeI_JHUq0blXeNnepvRBmC3wxoFHwHESVhzoRXHLPD1yDmsiz69IyJw1CBovv9jzrilVLyTM4qXs1XL8nOnE3xan47LRM8EDUPIZvQKQaDwx3KA4ppX6VEBBclx677JYIbq2ezzQCC7bhiWWOo=",
    "KF301_3P_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGCwZA4CZkhe-iximTMqr3hRu2di-xSAgss5FEwmWUct4_5uDKU8TLGmCvGpSmF-P6b5vvKykJWYv7uvnmWp0DzTK7s3qlCAA4zr2iEi2wBSKEzJ79sKk58SMcBB__qLU9u6X4OHQ_lZZfHWmpNi3cIDSeMVB_Bf8XhIJHsmlxZYexb9iFL",
    "KF301_4P_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHsQXXWENUvBNwoY8SPZ7fVcMWfsIHLeddxJClQe-yN_e827aG-MldRFFtoFZmxgsGefiHIn0ILh7oSapY-NxchHubfjY5dm8yAY5C4rpbmqEulfkFntOEkIx3z97rS8b_jnKtF46Lk57_DuQC2CHoGBma6TQr4JjiRn77qilcoCsCf4LC9",
    "KF2EDG_4P_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEHWwTmFvAkPGHucH5vjCIrbgFsLphZvzzoYM6SjCXwGEt4qXXRjCs3LN8Uahb28Al4tyc8YLjXuP-UzfiP5avxgpaqc1SSNXBYmdjRJfJvaSlSgIbyMFSRTuVcXwSHdXIXhi3Z7XIa5vgo_rsSE_5sYOajeP2y9xeOmFopTvmGcTV9pSrbgt30rLeF0etiEJ1iyFCysKpK",
    "BLXA_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHJWJNFxRlRjHWq1IH218Gw1M9LP6HacUhYh9ROuWqOn3DKTGs5bcek_MRKiLXX6misK8gXTcFhRHX8eq-ExED0P_x0Yhc9thK0Hzle6Mdd289xXn-j6KHX2hKrx_1kx3e8qbomZ_vPJVIDMEHnqvsa3MvJNrOhyXXhy8o=",
    "BLXA_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG2Mc8jWyr4T86ML6sw0QUxCTjpZtvF56sR6bPa5iNeh-uc6T1c4WJpI8LTH2S7XLXKDQqRCFe4OT0GvlpzNHnU7yqUFwl2PirfIFEabzu-ZSUB9coV2J1cKf7O4SkViXJ0O-zgVxx62q8rHZE6RTSM-Q==",
    "FUSE10A_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHBX_erdyCnBKmtCR-TSzyLP8VUVm0z1YR1oza5JRUS-VfF7-ptSQU0vP4m3Mxh8rTsJdjb1q_VaFM_Nm9WkxfUIg8px8xRdaX0HI6xxhBenFAEuv0_IwkUcjuFB2b5OIMXmm_AM43tcg8H6ngW8tuhLf-FlH9bsQg=",
    "FUSE10A_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH6OKSjVT5O3wF6hVvnBg8QjwAdVo113YJAz6ZLcHPpFkd1gEhDsUtlpRTl2av1G5WMogL3IqehOI2Cc1VssROhDRJKv4YQGXLpDuWldPK6KRnzb5S25p6z3NM7i5wpNuF1MEYjVx-R_095seh3Ovau438=",
    "S8050_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEq0aNmkMUWF2znoxkGH4Gb01Ygd8WWP0U-9hFqZY4YeASoinWWwE5ixHc-36Xs00YyQz1hy8SvNYKvH-1Z3F7SmHpoAPOmhv9v5CfMwkR56et2jpHkmkx4VKXkgWhi_i-0cIDYYXvQxb73OaCmfEU4CrrOMRx3G1r8B5hY3LdaU0Ft",
    "S8050_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFnR5ta_v9-Hecv3s0LI9I5jUhbBjzdU1nQIX3kEv3ZKYE4629qBYirN1MRpffksaBdjlf7AdIBmiG9TvyrUJDMFDxAvg8LofA2ogwtv7ffInlo_kHwvCOfEMbI9yK8sh5Q-ayUQI9d9XPUTIWkPQx8Mk7EsYv39_qUN9sM",
    "2N7000_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHMk071wkEUj5UWTojROBSO1zo6Tb5AmjXvA6kcsGqHrGtkqZ-kkLLtbWWA-1q0xVUs0ju8fhVSnG2jCoMne8yhbmNPsJobdfojoqadiSYwVaFTaE6gJg2auMs6nat1ckKG7pzAXRw43eO6zLN_tPfU",
    "C10uF_1206_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEpzsqziaCSwHzbGJWVzRGmVv3IeUX9qcYGnZsSiMCFUq4Kgte4fpvRbCD7eMgIUtYBSjFLwSjVR4nHoIDC67AFDJ4f6DQWJQkcmm-emyVpqjGAtxiBEYGcrNJkmyB3ok0vu0Mf",
    "C100nF_1206_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHU_Ngz4m6vjzN4BnF3P9UyOzQCO6RHh6PGR25dlwF99e7d_arXcMQA-3fpDi_F6boq9ira1aZ5W6VBGIlj6yexiK50pAhYf3A-8CndLOHgdmjvy0EiufIG7sMPERYGziaXGYONTmNeKZj4Sw==",
    "1N4148_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHbZVXt5Gh14606v_3ArqrVeTQdbnwowhsc8H8LK5SWqswjsrBf1SmzKU2BisTiLSAYuStuDIkSX_MN74jSz_gzyQgkIewYLOK0LdFSnD019Hif2aUqls7dDSby7U7s3ti_ZPiek7z8vQ3AavUXqjE9D-JViwy5yHIm1zwjkcPxvlSi29lPhdA=",
    "1N5819_SMA_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEv9jSWJiya8AA9e0c-ahcix14yreQsN7APZ8rImLb6u5AF6RG-NlCRQIDSseaEQzW1n-n3nNtfCIXoUqqZpTr2ma6rhctCn_50olOxnF6ZsZhwZcjRiJaYeEmSku00EEfj5BpZAN0=",
    "MOV14D471K_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGj9_4ytuWCK54wk6p5H8whtG30LRAWN2SB9lTMlHMyicR5Y_uAOE4Klnt1_LzsF-1sUi4G_Cs5vwnF75fJMvU17Iof2lt3pKCjVvNbhIAd3lkkAEutSStRlhXw-tolWxUEue610GlLyEg-STrUIDAETDg=",
    "MOV14D471K_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEIbZqIVdMNF6dshp5ot8BG6MMzfDNyz2lXG1VbaNx-cIiVzyftwvkNLFi4Sg7TSjG7sBZYijKPF5gG6k1Kj5JINFkKqPtbrNH8i6zEGHJNt2tdGaD0IwTUCQiZtE80fIRGKd6coroM-uJ_lH8XqYyGdec=",
    "XH254_4P_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGT5hwh42MS5-bmjJqc7TcYhgdRl4QfVa8VR5iVMHcCC9rEnopZrTolAE4xLLzQ6qLNjHtBWR_vH9CWwilTVPh4WyDIEovYRXXDUFkig8K-W_877nzOBvhKuBC2oe72sZYaKZUYlSBRnMEg0w8RZUE8e6ip6Ww1Z9m9WpAnQPn7AKlW",
    "HDR1x40_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFOG4MZpxiA0o5-1nZCOoj9E11OKDWWuhrDtL6iV5LFm8OFoDs7IBzPd6eIA7na5wm3q8XdWmBmWdegMxHOrid6MlY8bJ2NT3SCApOBsou7feR_MtDkdJf44O7CZR9Tc-erh6JTZTjaaiccNQtwXPJIBosmACR4PvMyqCg8bzXwAslalg==",
    "HDR1x40_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGYIR7EU726Smof2ZpTH6RVhQd_Lwo80DVbdYdmBB1xyxOF274YXMcYuBAbHh0fjhnp1kbFDEst4ldY5Vm1w5sd2It8GHLLxPbBABthvJpt_7ed_lU_V1s-4GmsDnrySBTBZtLcW3nw8oFAxKEjoL6T1IRbzohL9PYZkBdtbf7vMN7wnhlI_WC1",
    "LED1206_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEaF3emGcj24ZGOvRFor76pDu12NLtrb7UzzbrtBp8LNd18BNU36fouTwFsae9nsH4MWKuJXWWiHTpSd26-p9eGJCIEkFYRdHD0RG0dc0x8gXn2VUQKjVjcfhXGNdLvfrLfjm9KXedQSE5vTXbb9w==",
    "R10K_1206_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGB-_ZYhCklZba2GOytLQzcleJAk3o_dyBN8tOOqY4snT1ieVPM8zLf6nXMP9NoP6rAvoaooyBNxELbSun06CIZ8YZj_mBPXfw-zlq6v3METNRerCPAxQAU81ckZedi10W1CZhyB5Vo",
    "R22R_1206_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFaZs_-zXWT5tkvDnfDMY7pbrqlw6lAqsJccWemZwPUFNTVHY5OKKOW737DEajJ47UOiNoAcf3wvuPCuFmYLJeWepXetvRtuxgH0Ia53QAO8C4MpasN-DYSoAqVfz27Sq9QoG677Ek=",
    "R330R_1206_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGd2NHX_77LisaHQlfWJB_ghCm4qTIPpvSbfY7EsvcIsNGNDrq60P2aLKtbFt0VoZqDxBpNxs1Zsd8taXeRsh7XbXvZSVoVxrF3uFG2SiQ9LsOSv3qV8p1g1Pi_ypZ9b0BkvQBdcyQk",
    "R5K1_1206_banlinhkien": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEOFnyVaxQr_L3-yd847Fj4lbH70p3oGHL6_YV9XOvKCvB-Q1qPLv1C8DczUSk1OXv1Jf6hFD4fhJUkOrHvDKf3kKQxRX5RsnM4oR6juLWs-0OK1CCSrzOLlqAMGI_v8FrXcFA4f9gsdvqMO9Dedpc=",
    "SW_3x4_thegioiic": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEGnr1ULiG_bqEDfJojOW0Z5dHDrLmDVinWoEmKs12J5RqvJEsKw5iXbr4u-0VZf0VYq6G73IVanCEJfgtooHaBwAtPoZXJl_377ZZl7MWfWkCT-SGCe7j7cU9btg-8cvj4pFbEzNPE50oYx-oqlFUDBc2H",
}

results = {}
for k, u in urls.items():
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            final_url = resp.geturl()
            html = resp.read(200000).decode('utf-8', errors='ignore')
        m_title = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
        title = re.sub(r'\s+', ' ', m_title.group(1)).strip() if m_title else ''
        # Extract price patterns (JSON-LD price, meta price, VND text)
        prices = []
        for pat in [
            r'"price"\s*:\s*"?([0-9][0-9.,]*)"?',
            r'itemprop="price"[^>]*content="([0-9][0-9.,]*)"',
            r'([0-9]{1,3}(?:[.,][0-9]{3})+)\s*(?:đ|₫|VND|vnđ)',
            r'([0-9]{3,6})\s*(?:đ|₫)\s*/\s*(?:Cái|Con|Chiếc|Vỉ|Dây|Thanh)'
        ]:
            ms = re.findall(pat, html, re.I)
            if ms:
                prices.extend(ms[:3])
        results[k] = {"url": final_url, "title": title[:100], "prices": prices[:5]}
    except Exception as e:
        results[k] = {"err": str(e)}

out = r'D:\GitHub\Smart_Power_Outlet\hardware\version_2_VN_DIY\scripts\vn_links_resolved.json'
open(out, 'w', encoding='utf-8').write(json.dumps(results, indent=2, ensure_ascii=False))
for k, v in results.items():
    if 'err' in v:
        print(f"ERR {k}: {v['err']}")
    else:
        print(f"OK  {k:22s} | {v['prices'][:2]} | {v['url']}")
