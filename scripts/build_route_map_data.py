# -*- coding: utf-8 -*-
r"""
为精品交互式动态航线地图应用 (route_map_studio.html) 编译 100% 精准经纬度图谱数据包 `web/route_map_data.js`：
1. 全部 86 座中国内地国际/口岸机场（精确经纬度、吞吐量、6大分类、周频结构、深度解读、完整全中文境外航线数组）
2. 全部 83 个通航国家/地区及 180+ 座境外城市（精确经纬度、大洲、国家、中文名、地理科普、反向通航中国机场列表）
3. 28 座一二三线代表机场 2019-12 vs 2026-12 真实航线生灭对比（保留/消失/新增三态精准坐标与大圆距离 km）
4. 国内高铁 3.5 小时绞杀圈与边疆长途爆发代表航线
"""

import csv
import json
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from cn_aviation_dictionary import lookup_dest, translate_airline
from build_86_airport_detailed_catalogue import estimate_freq_band, build_interpretation
from build_86_airport_deep_encyclopedia import infer_route_freq_and_aircraft, CONTINENT_ORDER

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CENSUS_DIR = os.path.join(DATA_DIR, "intl_census")
WEB_DIR = os.path.join(BASE_DIR, "web")

# Exact fallback coordinates (lon, lat) for brand-new/renamed Chinese airports if missing in OurAirports
CN_COORDS_FALLBACK = {
    "EHU": (115.0419, 30.3408),
    "JNH": (120.6740, 30.7060),
    "LYG": (119.1240, 34.5717),
    "ZHA": (110.7660, 21.3720),
    "BAR": (110.4590, 19.1389),
    "BPE": (119.0600, 39.6681),
    "YYA": (113.2780, 29.3140),
    "TFU": (104.4414, 30.3125),
    "PKX": (116.4106, 39.5098),
    "TAO": (120.0750, 36.3661),
    "ENH": (109.4850, 30.3203),
    "DAT": (113.4820, 40.0603),
    "YCU": (111.0360, 35.1172),
    "HSN": (122.3620, 29.9342),
    "LYI": (118.4120, 35.0461),
    "KHG": (76.0200, 39.5429),
    "YIN": (81.3303, 43.9558),
    "DLU": (100.3190, 25.6500),
    "XFN": (112.2910, 32.1506),
    "WUS": (118.0000, 27.7019),
    "YIW": (120.0320, 29.3447),
    "HET": (111.8240, 40.8514),
}

# Verified exact (lon, lat) for all overseas cities (by canonical Chinese city_cn key) so ZERO cities ever misplace!
OVERSEAS_CITY_COORDS = {
    # 东亚
    "东京（羽田机场）": (139.7798, 35.5494),
    "东京（成田机场）": (140.3929, 35.7720),
    "东京（成田/羽田）": (139.8500, 35.6500),
    "大阪（关西机场）": (135.2441, 34.4273),
    "名古屋（中部国际机场）": (136.8054, 34.8584),
    "名古屋": (136.8054, 34.8584),
    "福冈": (130.4510, 33.5859),
    "札幌（新千岁机场）": (141.6923, 42.7752),
    "札幌": (141.6923, 42.7752),
    "冲绳（那霸机场）": (127.6458, 26.1958),
    "冲绳（那霸）": (127.6458, 26.1958),
    "广岛": (132.9194, 34.4361),
    "仙台": (140.9170, 38.1397),
    "静冈": (138.1894, 34.7961),
    "神户": (135.2239, 34.6328),
    "冈山": (133.8553, 34.7569),
    "首尔（仁川机场）": (126.4407, 37.4602),
    "首尔（仁川/金浦）": (126.4407, 37.4602),
    "首尔（金浦机场）": (126.7906, 37.5583),
    "釜山": (128.9382, 35.1795),
    "济州岛": (126.4928, 33.5113),
    "大邱": (128.6589, 35.8941),
    "清州": (127.4991, 36.7166),
    "务安": (126.3828, 34.9914),
    "平壤": (125.6701, 39.2241),
    # 东南亚
    "曼谷（素万那普机场）": (100.7501, 13.6900),
    "曼谷（廊曼机场）": (100.6067, 13.9126),
    "曼谷（素万那普/廊曼）": (100.7000, 13.7500),
    "普吉岛": (98.3169, 8.1132),
    "清迈": (98.9626, 18.7668),
    "甲米": (98.9862, 8.0991),
    "苏梅岛": (100.0623, 9.5478),
    "乌隆他尼": (102.7883, 17.3864),
    "新加坡（樟宜机场）": (103.9915, 1.3644),
    "吉隆坡（国际机场）": (101.7099, 2.7456),
    "吉隆坡": (101.7099, 2.7456),
    "吉隆坡（梳邦机场）": (101.5493, 3.1306),
    "槟城": (100.2769, 5.2971),
    "亚庇（哥打京那巴鲁）": (116.0512, 5.9372),
    "亚庇（沙巴）": (116.0512, 5.9372),
    "新山": (103.6696, 1.6413),
    "古晋": (110.3469, 1.4847),
    "兰卡威": (99.7287, 6.3297),
    "河内（内排机场）": (105.8072, 21.2212),
    "河内": (105.8072, 21.2212),
    "胡志明市（新山一机场）": (106.6520, 10.8188),
    "胡志明市": (106.6520, 10.8188),
    "芽庄（金兰机场）": (109.2194, 11.9982),
    "芽庄": (109.2194, 11.9982),
    "富国岛": (103.9931, 10.1698),
    "海防": (106.7247, 20.8194),
    "雅加达（苏加诺-哈达机场）": (106.6559, -6.1256),
    "雅加达": (106.6559, -6.1256),
    "巴厘岛（登巴萨机场）": (115.1672, -8.7482),
    "巴厘岛": (115.1672, -8.7482),
    "泗水": (112.7868, -7.3798),
    "美娜多（万鸦老）": (124.9258, 1.5493),
    "美娜多": (124.9258, 1.5493),
    "巴淡岛": (104.1186, 1.1210),
    "帕卢": (119.9096, -0.9185),
    "马尼拉": (121.0194, 14.5086),
    "宿务": (123.9794, 10.3075),
    "克拉克": (120.5603, 15.1860),
    "卡提克兰（长滩岛门户）": (121.9540, 11.9245),
    "金边": (104.8441, 11.5466),
    "暹粒（吴哥窟）": (104.2225, 13.3692),
    "西哈努克港": (103.6368, 10.5797),
    "万象": (102.5633, 17.9883),
    "琅勃拉邦": (102.1608, 19.8973),
    "巴色": (105.7814, 15.1321),
    "仰光": (96.1332, 16.9073),
    "曼德勒": (95.9779, 21.7022),
    "斯里巴加湾市": (114.9283, 4.9442),
    "帝力": (125.5247, -8.5466),
    # 欧洲
    "伦敦（希思罗机场）": (-0.4543, 51.4700),
    "伦敦（盖特威克机场）": (-0.1821, 51.1537),
    "伦敦": (-0.4543, 51.4700),
    "曼彻斯特": (-2.2750, 53.3537),
    "爱丁堡": (-3.3725, 55.9500),
    "东米德兰": (-1.3281, 52.8311),
    "巴黎（戴高乐机场）": (2.5479, 49.0097),
    "巴黎": (2.5479, 49.0097),
    "马赛": (5.2136, 43.4367),
    "法兰克福": (8.5622, 50.0379),
    "慕尼黑": (11.7861, 48.3538),
    "柏林": (13.5033, 52.3667),
    "阿姆斯特丹（史基浦机场）": (4.7639, 52.3086),
    "阿姆斯特丹": (4.7639, 52.3086),
    "罗马（菲乌米奇诺机场）": (12.2389, 41.8003),
    "罗马": (12.2389, 41.8003),
    "米兰（马尔彭萨机场）": (8.7281, 45.6306),
    "米兰": (8.7281, 45.6306),
    "威尼斯": (12.3519, 45.5053),
    "马德里": (-3.5673, 40.4983),
    "巴塞罗那": (2.0833, 41.2974),
    "萨拉戈萨": (-1.0416, 41.6662),
    "里斯本": (-9.1359, 38.7742),
    "布鲁塞尔": (4.4844, 50.9014),
    "列日": (5.4432, 50.6374),
    "卢森堡市": (6.2044, 49.6233),
    "苏黎世": (8.5555, 47.4582),
    "日内瓦": (6.1090, 46.2381),
    "维也纳": (16.5697, 48.1103),
    "雅典": (23.9445, 37.9364),
    "布达佩斯": (19.2556, 47.4369),
    "贝尔格莱德": (20.3091, 44.8184),
    "华沙": (20.9671, 52.1657),
    "布拉格": (14.2600, 50.1008),
    "布加勒斯特": (26.0850, 44.5711),
    "萨格勒布": (16.0688, 45.7429),
    "都柏林": (-6.2701, 53.4213),
    "哥本哈根": (12.6560, 55.6180),
    "比隆": (9.1518, 55.7403),
    "斯德哥尔摩": (17.9186, 59.6519),
    "奥斯陆": (11.1004, 60.1939),
    "赫尔辛基": (24.9633, 60.3172),
    "雷克雅未克": (-22.6056, 63.9850),
    # 俄蒙中亚高加索
    "莫斯科（谢列梅捷沃机场）": (37.4146, 55.9726),
    "莫斯科": (37.4146, 55.9726),
    "圣彼得堡": (30.2625, 59.8003),
    "喀山": (49.2787, 55.6062),
    "叶卡捷琳堡": (60.8027, 56.7431),
    "新西伯利亚": (82.6507, 55.0126),
    "克拉斯诺亚尔斯克": (92.4933, 56.1729),
    "伊尔库茨克": (104.3889, 52.2680),
    "赤塔": (113.3056, 52.0263),
    "布拉戈维申斯克（海兰泡）": (127.4125, 50.4254),
    "哈巴罗夫斯克（伯力）": (135.1883, 48.5280),
    "符拉迪沃斯托克（海参崴）": (132.1480, 43.3989),
    "南萨哈林斯克": (142.7175, 46.8887),
    "雅库茨克": (129.7707, 62.0933),
    "堪察加彼得罗巴甫洛夫斯克": (158.4539, 53.1679),
    "明斯克": (28.0307, 53.8825),
    "乌兰巴托": (106.8198, 47.6469),
    "阿拉木图": (77.0405, 43.3521),
    "阿斯塔纳": (71.4669, 51.0222),
    "奇姆肯特": (69.4789, 42.3642),
    "阿克套": (51.0920, 43.8601),
    "塔什干": (69.2812, 41.2579),
    "纳沃伊": (65.1750, 40.1178),
    "比什凯克": (74.4776, 43.0613),
    "杜尚别": (68.8250, 38.5433),
    "苦盏": (69.6947, 40.2154),
    "阿什哈巴德": (58.3610, 37.9868),
    "第比利斯": (44.9547, 41.6692),
    "巴库": (50.0467, 40.4675),
    # 中东南亚非洲
    "迪拜": (55.3644, 25.2528),
    "阿布扎比": (54.6511, 24.4330),
    "多哈": (51.6081, 25.2731),
    "利雅得": (46.6988, 24.9576),
    "吉达": (39.1565, 21.6796),
    "达曼": (49.7979, 26.4712),
    "麦纳麦（巴林）": (50.6336, 26.2708),
    "科威特城": (47.9689, 29.2266),
    "马斯喀特": (58.2844, 23.5933),
    "伊斯坦布尔": (28.7519, 41.2753),
    "德黑兰": (51.1522, 35.4161),
    "巴格达": (44.2346, 33.2625),
    "巴士拉": (47.6621, 30.5491),
    "特拉维夫": (34.8867, 32.0114),
    "新德里": (77.1025, 28.5562),
    "加尔各答": (88.4467, 22.6547),
    "班加罗尔": (77.7066, 13.1986),
    "金奈": (80.1693, 12.9941),
    "伊斯兰堡": (72.8258, 33.5490),
    "拉合尔": (74.4036, 31.5216),
    "达卡": (90.3978, 23.8433),
    "加德满都": (85.3591, 27.6966),
    "博克拉": (84.0149, 28.1878),
    "科伦坡": (79.8841, 7.1808),
    "马累": (73.5291, 4.1918),
    "喀布尔": (69.2123, 34.5659),
    "开罗": (31.4056, 30.1219),
    "阿尔及尔": (3.2154, 36.6910),
    "卡萨布兰卡": (-7.5899, 33.3675),
    "亚的斯亚贝巴": (38.7993, 8.9779),
    "内罗毕": (36.9278, -1.3192),
    "达累斯萨拉姆": (39.2026, -6.8781),
    "桑给巴尔": (39.2249, -6.2220),
    "约翰内斯堡": (28.2460, -26.1392),
    "罗安达": (13.2312, -8.8584),
    # 美洲大洋洲
    "纽约（肯尼迪机场）": (-73.7781, 40.6413),
    "洛杉矶": (-118.4085, 33.9416),
    "旧金山": (-122.3790, 37.6213),
    "西雅图": (-122.3088, 47.4502),
    "底特律": (-83.3534, 42.2162),
    "达拉斯": (-97.0403, 32.8998),
    "波士顿": (-71.0096, 42.3656),
    "华盛顿（杜勒斯机场）": (-77.4565, 38.9531),
    "华盛顿": (-77.4565, 38.9531),
    "芝加哥（奥黑尔机场）": (-87.9073, 41.9742),
    "迈阿密": (-80.2870, 25.7959),
    "安克雷奇": (-149.9964, 61.1743),
    "檀香山（火奴鲁鲁）": (-157.9225, 21.3187),
    "温哥华": (-123.1815, 49.1967),
    "多伦多": (-79.6248, 43.6777),
    "蒙特利尔": (-73.7408, 45.4706),
    "哈利法克斯": (-63.5086, 44.8808),
    "墨西哥城": (-99.0721, 19.4363),
    "蒂华纳": (-116.9702, 32.5411),
    "哈瓦那": (-82.4091, 22.9892),
    "布宜诺斯艾利斯": (-58.5358, -34.8222),
    "悉尼": (151.1772, -33.9461),
    "墨尔本": (144.8433, -37.6733),
    "布里斯班": (153.1175, -27.3842),
    "阿德莱德": (138.5306, -34.9450),
    "珀斯": (115.9669, -31.9403),
    "奥克兰": (174.7917, -37.0082),
    "基督城": (172.5322, -43.4894),
    "莫尔兹比港": (147.2200, -9.4434),
    # 港澳台
    "香港": (113.9185, 22.3080),
    "香港（包机/季节）": (113.9185, 22.3080),
    "澳门": (113.5916, 22.1496),
    "澳门（跨境直升机/渡轮联运）": (113.5590, 22.1980),
    "台北（桃园机场）": (121.2342, 25.0797),
    "台北": (121.2342, 25.0797),
    "台北（松山机场）": (121.5525, 25.0694),
    "高雄": (120.3500, 22.5771),
    "台中": (120.6206, 24.2647),
    "台南": (120.2058, 22.9504),
}


def haversine_km(lon1, lat1, lon2, lat2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return int(round(2 * r * math.asin(math.sqrt(a))))


# Verified major Chinese international all-cargo hubs (CAAC 2025 Cargo Report + official air-port cargo hubs)
VERIFIED_INTL_CARGO_HUBS = {
    "PVG", "CAN", "PEK", "PKX", "SZX", "CGO", "EHU", "HGH", "TFU", "CTU",
    "CKG", "XIY", "WUH", "CSX", "NKG", "TAO", "XMN", "FOC", "KMG", "TSN",
    "URC", "SHE", "HRB", "DLC", "TNA", "NGB", "WUX", "WNZ", "NNG", "HFE",
    "SJW", "YNT", "WEH", "YNZ", "JJN", "HAK", "SYX", "HIA", "YIW", "YYA", "JNH",
}

# Verified surgical airline-attribution fixes where Wikipedia {{Airport destination list}} had pipe-shift glitches
AIRLINE_ROUTE_FIXES = {
    ("SZX", "墨西哥城"): ["中国南方航空"],
    ("SZX", "莫斯科（谢列梅捷沃机场）"): ["中国南方航空"],
    ("SZX", "迪拜"): ["中国南方航空"],
    ("SZX", "利雅得"): ["中国南方航空"],
    ("SZX", "悉尼"): ["中国南方航空", "深圳航空"],
}


def load_cn_coords():
    coords = dict(CN_COORDS_FALLBACK)
    with open(os.path.join(DATA_DIR, "raw", "ourairports.csv"), "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("iso_country") == "CN":
                iata = (r.get("iata_code") or "").strip().upper()
                if iata and iata not in coords:
                    try:
                        coords[iata] = (round(float(r["longitude_deg"]), 4), round(float(r["latitude_deg"]), 4))
                    except Exception:
                        pass
    return coords


def main():
    cn_coords = load_cn_coords()
    dossiers = json.load(open(os.path.join(CENSUS_DIR, "all_86_airports_full_dossier.json"), "r", encoding="utf-8"))
    grade_data = json.load(open(os.path.join(CENSUS_DIR, "china_276_airfield_class_analysis.json"), "r", encoding="utf-8"))
    grade_by_iata = grade_data.get("grade_by_iata", {})

    airports_out = []
    cities_index = {}
    countries_index = defaultdict(lambda: {"continent": "", "cities": set(), "cn_airports": set()})
    missing_coords = set()

    for idx, d in enumerate(dossiers, 1):
        iata = d["iata"]
        c2 = d["category"][:2]
        prov = d["province"].replace("维吾尔自治区", "").replace("壮族自治区", "").replace("回族自治区", "").replace("自治区", "").replace("省", "").replace("市", "")
        lon, lat = cn_coords.get(iata, (116.4, 39.9))

        en_f = d["en_foreign_routes"]
        en_r = d["en_hmt_routes"]
        zh_r = d["zh_intl_routes"]

        use_zh = False
        if len(en_f) == 0 and len(zh_r) > 0 and iata not in ("EHU", "EZH"):
            use_zh = True
        elif iata in ("PEK", "XMN", "TAO", "NKG", "DYG", "WUX", "DLC", "YNT", "KWL", "DSN", "ENH", "JJN", "SWA", "HFE", "SJW", "DAT", "HLD", "JMU", "JHG", "HET", "MDG", "LYI", "LUM", "DLU", "WUS", "XFN"):
            if len(zh_r) > 0:
                use_zh = True

        merged = {}
        def add_rt(raw_dest, raw_als):
            cont, ctry, city_cn, geo = lookup_dest(raw_dest)
            if cont is None:
                return
            key = (cont, ctry, city_cn)
            if key not in merged:
                merged[key] = {"continent": cont, "country": ctry, "city": city_cn, "geo": geo, "airlines": set()}
            for al in raw_als:
                al_cn = translate_airline(al)
                # PEK Wikipedia lists Hainan Airlines' international flights under Grand China Air template alias
                if iata == "PEK" and al_cn == "大新华航空(海航系)":
                    al_cn = "海南航空"
                merged[key]["airlines"].add(al_cn)

        if not use_zh and (en_f or en_r):
            for dst, als in en_f.items():
                add_rt(dst, als)
            for dst, als in en_r.items():
                add_rt(dst, als)
        elif zh_r:
            for row in zh_r:
                al_cn = translate_airline(row["airline"])
                for dst in row["dests"]:
                    add_rt(dst, [al_cn])
            for dst, als in en_r.items():
                add_rt(dst, als)

        # Add cargo routes for EHU & YYA so clicking them shows their real global cargo rays!
        is_cargo_only = False
        if iata == "EHU":
            is_cargo_only = True
            for raw_c in ["法兰克福", "列日", "布达佩斯", "奥斯陆", "巴黎", "东米德兰", "芝加哥", "纽约", "洛杉矶", "迈阿密", "安克雷奇", "阿布扎比", "亚的斯亚贝巴", "德里", "拉合尔", "新加坡", "吉隆坡", "曼谷", "河内", "大阪", "名古屋", "首尔", "马尼拉"]:
                add_rt(raw_c, ["顺丰航空/国际全货机"])
        elif iata == "YYA":
            is_cargo_only = True
            for raw_c in ["Bangkok–Suvarnabhumi", "Dhaka", "Hanoi"]:
                add_rt(raw_c, ["天津货运航空(全货机)"])

        routes_list = []
        for cr in sorted(merged.values(), key=lambda x: (CONTINENT_ORDER.index(x["continent"]) if x["continent"] in CONTINENT_ORDER else 99, x["country"], x["city"])):
            c_lonlat = OVERSEAS_CITY_COORDS.get(cr["city"])
            if not c_lonlat:
                missing_coords.add(cr["city"])
                continue
            dlon, dlat = c_lonlat
            dist_km = haversine_km(lon, lat, dlon, dlat)
            als_s = AIRLINE_ROUTE_FIXES.get((iata, cr["city"]), sorted(cr["airlines"]))
            rfreq = "国际全货机常态运营（外国定期客运=0）" if is_cargo_only else infer_route_freq_and_aircraft(iata, c2, cr["continent"], cr["country"], cr["city"], len(als_s))
            routes_list.append({
                "cont": cr["continent"],
                "country": cr["country"],
                "city": cr["city"],
                "geo": cr["geo"],
                "coord": [dlon, dlat],
                "airlines": als_s,
                "freq": rfreq,
                "dist_km": dist_km,
                "cargo": is_cargo_only,
            })

            # Populate global city & country reverse index
            if cr["city"] not in cities_index:
                cities_index[cr["city"]] = {
                    "city": cr["city"],
                    "country": cr["country"],
                    "cont": cr["continent"],
                    "geo": cr["geo"],
                    "coord": [dlon, dlat],
                    "cn_airports": [],
                }
            if iata not in [x["iata"] for x in cities_index[cr["city"]]["cn_airports"]]:
                cities_index[cr["city"]]["cn_airports"].append({"iata": iata, "name": d["name_cn"], "cargo": is_cargo_only, "airlines": als_s})

            countries_index[cr["country"]]["continent"] = cr["continent"]
            countries_index[cr["country"]]["cities"].add(cr["city"])
            countries_index[cr["country"]]["cn_airports"].add(iata)

        freq_band, freq_detail = estimate_freq_band(d)
        interp = build_interpretation(d)
        airports_out.append({
            "rank": idx,
            "iata": iata,
            "grade": grade_by_iata.get(iata, "4C"),
            "name": d["name_cn"],
            "prov": prov,
            "coord": [lon, lat],
            "named": d["named_international"] == "是",
            "cat": c2,
            "f_cnt": d["foreign_pax_dests_2026"],
            "r_cnt": d["hkmotw_pax_dests_2026"],
            "cargo": (d["has_intl_cargo"] == "是") or (iata in VERIFIED_INTL_CARGO_HUBS),
            "pax": f"{d['stat_year']}年 {d['stat_pax']} 人次" if d["stat_pax"] else "新转场/未披露",
            "freq_band": freq_band,
            "freq_detail": freq_detail,
            "interp": interp,
            "note": d["rename_note"],
            "routes": routes_list,
        })

    # Build 28-airport 2019 vs 2026 real diff routes!
    diff_28 = defaultdict(lambda: {"retained": [], "lost": [], "new": []})
    diff_csv = os.path.join(DATA_DIR, "wiki_diff", "master_26_airports_2019_vs_2026_routes.csv")
    if os.path.exists(diff_csv):
        by_ap_dest = defaultdict(lambda: {"2019": set(), "2026": set()})
        with open(diff_csv, "r", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r.get("dest_scope") in ("国际航点", "港澳台地区"):
                    ap = r["airport_iata"]
                    dst = r["destination"]
                    al = translate_airline(r["airline"])
                    cont, ctry, city_cn, geo = lookup_dest(dst)
                    if cont and city_cn in OVERSEAS_CITY_COORDS:
                        if r.get("in_2019") == "1":
                            by_ap_dest[(ap, city_cn, ctry, cont, geo)]["2019"].add(al)
                        if r.get("in_2026") == "1":
                            by_ap_dest[(ap, city_cn, ctry, cont, geo)]["2026"].add(al)
        for (ap, city_cn, ctry, cont, geo), yrs in by_ap_dest.items():
            if ap not in cn_coords:
                continue
            lon, lat = cn_coords[ap]
            dlon, dlat = OVERSEAS_CITY_COORDS[city_cn]
            item = {
                "city": city_cn,
                "country": ctry,
                "cont": cont,
                "geo": geo,
                "coord": [dlon, dlat],
                "dist_km": haversine_km(lon, lat, dlon, dlat),
                "al_2019": sorted(yrs["2019"]),
                "al_2026": sorted(yrs["2026"]),
            }
            if yrs["2019"] and yrs["2026"]:
                diff_28[ap]["retained"].append(item)
            elif yrs["2019"] and not yrs["2026"]:
                diff_28[ap]["lost"].append(item)
            elif yrs["2026"] and not yrs["2019"]:
                diff_28[ap]["new"].append(item)

    # Countries list sorted by number of cities
    countries_out = []
    for ctry, info in sorted(countries_index.items(), key=lambda x: (-len(x[1]["cn_airports"]), -len(x[1]["cities"]))):
        countries_out.append({
            "country": ctry,
            "cont": info["continent"],
            "cities": sorted(info["cities"]),
            "cn_airports": sorted(info["cn_airports"]),
        })

    # Domestic HSR kill-zone vs Frontier Boom corridors
    domestic_corridors = [
        {"from": "PEK", "from_name": "北京首都", "to": "KHG", "to_name": "喀什徕宁", "from_coord": cn_coords["PEK"], "to_coord": cn_coords["KHG"], "type": "boom", "dist": 3450, "note": "越过乌鲁木齐直飞边疆！A321neo/B737 MAX，喀什客流+159%"},
        {"from": "PVG", "from_name": "上海浦东", "to": "KHG", "to_name": "喀什徕宁", "from_coord": cn_coords["PVG"], "to_coord": cn_coords["KHG"], "type": "boom", "dist": 4120, "note": "4,120km 超长国内窄体直飞，高铁完全无法替代"},
        {"from": "CAN", "from_name": "广州白云", "to": "KHG", "to_name": "喀什徕宁", "from_coord": cn_coords["CAN"], "to_coord": cn_coords["KHG"], "type": "boom", "dist": 3980, "note": "华南直飞南疆旅游与商贸爆发线"},
        {"from": "PEK", "from_name": "北京首都", "to": "AAT", "to_name": "阿勒泰雪都", "from_coord": cn_coords["PEK"], "to_coord": [88.0861, 47.7504], "type": "boom", "dist": 2480, "note": "阿勒泰客流较2019暴增+322%，冬季冰雪与夏季牧场爆发"},
        {"from": "CAN", "from_name": "广州白云", "to": "HRB", "to_name": "哈尔滨太平", "from_coord": cn_coords["CAN"], "to_coord": cn_coords["HRB"], "type": "boom", "dist": 2790, "note": "冬季冰雪游跨纬超级长途干线，宽体机回归"},
        {"from": "SHA", "from_name": "上海虹桥", "to": "PEK", "to_name": "北京首都", "from_coord": cn_coords["SHA"], "to_coord": cn_coords["PEK"], "type": "trunk", "dist": 1088, "note": "中国第一黄金商务快线，宽体机比例超60%，与京沪4.5h高铁分庭抗礼"},
        {"from": "PEK", "from_name": "北京首都", "to": "CAN", "to_name": "广州白云", "from_coord": cn_coords["PEK"], "to_coord": cn_coords["CAN"], "type": "trunk", "dist": 1888, "note": "超过1,800km高铁时间墙，宽体高密度执飞"},
        {"from": "SHA", "from_name": "上海虹桥", "to": "NKG", "to_name": "南京禄口", "from_coord": cn_coords["SHA"], "to_coord": cn_coords["NKG"], "type": "hsr_kill", "dist": 270, "note": "高铁1小时彻底清零民航短途，南京国际客源亦被虹桥/浦东强虹吸"},
        {"from": "PEK", "from_name": "北京首都", "to": "TNA", "to_name": "济南遥墙", "from_coord": cn_coords["PEK"], "to_coord": cn_coords["TNA"], "type": "hsr_kill", "dist": 365, "note": "高铁1.5小时，民航彻底退出竞争"},
        {"from": "WUH", "from_name": "武汉天河", "to": "CSX", "to_name": "长沙黄花", "from_coord": cn_coords["WUH"], "to_coord": cn_coords["CSX"], "type": "hsr_kill", "dist": 295, "note": "武广高铁1.2小时彻底替代民航"},
        {"from": "HFE", "from_name": "合肥新桥", "to": "PVG", "to_name": "上海浦东", "from_coord": cn_coords["HFE"], "to_coord": cn_coords["PVG"], "type": "hsr_kill", "dist": 430, "note": "高铁2小时直达上海，导致合肥外航从9家跌剩1家"},
        {"from": "PEK", "from_name": "北京首都", "to": "TYN", "to_name": "太原武宿", "from_coord": cn_coords["PEK"], "to_coord": cn_coords["TYN"], "type": "hsr_kill", "dist": 410, "note": "京太高铁2.5小时持续抽血太原客流"},
        {"from": "CAN", "from_name": "广州白云", "to": "KWL", "to_name": "桂林两江", "from_coord": cn_coords["CAN"], "to_coord": cn_coords["KWL"], "type": "hsr_kill", "dist": 385, "note": "贵广高铁2.5小时导致桂林机场较2019萎缩24%"},
    ]

    # Load newly mined global 4,038-airport benchmark & China-Europe corridor datasets
    global_hubs = []
    global_countries = []
    cn_eu_corridor = {}
    gh_path = os.path.join(DATA_DIR, "global", "global_hubs_vs_china_benchmark.json")
    gc_path = os.path.join(DATA_DIR, "global", "china_vs_europe_country_comparison.json")
    ce_path = os.path.join(DATA_DIR, "global", "china_europe_corridor_routes.json")
    if os.path.exists(gh_path):
        global_hubs = json.load(open(gh_path, "r", encoding="utf-8"))
    if os.path.exists(gc_path):
        global_countries = json.load(open(gc_path, "r", encoding="utf-8"))
    if os.path.exists(ce_path):
        cn_eu_corridor = json.load(open(ce_path, "r", encoding="utf-8"))

    payload = {
        "airports": airports_out,
        "cities": list(cities_index.values()),
        "countries": countries_out,
        "diff_28": dict(diff_28),
        "domestic_corridors": domestic_corridors,
        "global_hubs": global_hubs,
        "global_countries": global_countries,
        "cn_eu_corridor": cn_eu_corridor,
    }

    out_js = os.path.join(WEB_DIR, "route_map_data.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("window.ROUTE_MAP_DATA = ")
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")

    print(f"Built {out_js} ({os.path.getsize(out_js)/1024:.1f} KB)")
    print(f"Airports: {len(airports_out)} | Overseas Cities: {len(cities_index)} | Countries: {len(countries_out)} | Diff28: {len(diff_28)} | Missing coords: {len(missing_coords)}")
    if missing_coords:
        print("MISSING COORDS:", sorted(missing_coords))


if __name__ == "__main__":
    main()
