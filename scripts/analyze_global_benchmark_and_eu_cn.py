# -*- coding: utf-8 -*-
r"""
深度挖掘 GitHub 全球每周更新航线库 `data/global/airline_routes.json`（4,038 座全球机场）：
1. 全球 24 大超级枢纽对标（中国 6 大枢纽 vs 欧洲 6 大枢纽 vs 中东/亚太/北美 12 大枢纽）：
   总航点、国内航点、国际航点、国际航点占比%、通达国家数、驻场航司数、平均国际飞行时长(min)
2. 国家维度横评（中国内地 vs 德国/英国/法国/意大利/西班牙/土耳其/美国/日本/韩国）：
   有国际航线机场数、平均国际航点数、Top3枢纽集中度
3. 中欧直飞走廊全量解剖：
   提取全部中国内地 ↔ 欧洲（不含俄罗斯/白俄罗斯）直飞城际航线，统计中方独家 vs 中欧共飞 vs 欧方独家比例、实际飞行时长与俄领空绕飞对比数据！
"""

import json
import os
from collections import defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLOBAL_JSON = os.path.join(BASE_DIR, "data", "global", "airline_routes.json")
OUT_DIR = os.path.join(BASE_DIR, "data", "global")

CN_CARRIER_CODES = {
    "CA", "MU", "CZ", "HU", "ZH", "MF", "3U", "HO", "9C", "FM", "SC", "JD",
    "GS", "PN", "8L", "GJ", "EU", "KN", "TV", "AQ", "NS", "UQ", "Y8", "DR",
    "DZ", "FU", "GX", "G5", "BK", "KY", "OQ", "QW", "RY", "A6", "JR", "9H", "LT",
}

EURO_COUNTRIES_WEST_CENTRAL = {
    "GB", "FR", "DE", "NL", "IT", "ES", "PT", "BE", "LU", "CH", "AT", "SE",
    "NO", "DK", "FI", "IE", "PL", "CZ", "HU", "GR", "RO", "BG", "HR", "RS",
    "SK", "SI", "IS", "MT", "CY", "EE", "LV", "LT",
}

BENCHMARK_HUBS = [
    # China
    ("PVG", "上海浦东", "中国内地"),
    ("CAN", "广州白云", "中国内地"),
    ("PEK", "北京首都", "中国内地"),
    ("PKX", "北京大兴", "中国内地"),
    ("SZX", "深圳宝安", "中国内地"),
    ("TFU", "成都天府", "中国内地"),
    # Europe
    ("IST", "伊斯坦布尔", "欧洲/欧亚"),
    ("FRA", "法兰克福", "欧洲"),
    ("CDG", "巴黎戴高乐", "欧洲"),
    ("AMS", "阿姆斯特丹", "欧洲"),
    ("LHR", "伦敦希思罗", "欧洲"),
    ("MAD", "马德里", "欧洲"),
    ("FCO", "罗马菲乌米奇诺", "欧洲"),
    ("MUC", "慕尼黑", "欧洲"),
    # Middle East & East Asia
    ("DXB", "迪拜国际", "中东"),
    ("DOH", "多哈哈马德", "中东"),
    ("SIN", "新加坡樟宜", "亚太"),
    ("ICN", "首尔仁川", "亚太"),
    ("HKG", "中国香港", "港澳台"),
    ("HND", "东京羽田", "亚太"),
    ("NRT", "东京成田", "亚太"),
    # North America
    ("JFK", "纽约肯尼迪", "北美"),
    ("ATL", "亚特兰大", "北美"),
    ("LAX", "洛杉矶", "北美"),
]

COUNTRY_BENCHMARK_LIST = [
    ("CN", "中国内地"),
    ("US", "美国"),
    ("GB", "英国"),
    ("DE", "德国"),
    ("FR", "法国"),
    ("ES", "西班牙"),
    ("IT", "意大利"),
    ("TR", "土耳其"),
    ("JP", "日本"),
    ("KR", "韩国"),
]


def main():
    db = json.load(open(GLOBAL_JSON, "r", encoding="utf-8"))
    print(f"Loaded {len(db)} global airports from Jonty/airline-route-data.")

    # 1. Global 24 Mega-Hubs Benchmark
    hub_rows = []
    for iata, name_cn, region in BENCHMARK_HUBS:
        ap = db.get(iata)
        if not ap:
            continue
        my_cc = ap["country_code"]
        dom_cnt = 0
        intl_cnt = 0
        intl_countries = set()
        carriers_all = set()
        intl_carriers = set()
        intl_mins = []
        intl_kms = []
        for rt in ap.get("routes", []):
            dst = db.get(rt["iata"])
            if not dst:
                continue
            dst_cc = dst["country_code"]
            c_codes = {c["iata"] for c in rt.get("carriers", [])}
            carriers_all.update(c_codes)
            # Treat HK/MO/TW as regional/external for CN consistency, or pure country_code != my_cc
            if dst_cc == my_cc:
                dom_cnt += 1
            else:
                intl_cnt += 1
                intl_countries.add(dst_cc)
                intl_carriers.update(c_codes)
                if rt.get("min"):
                    intl_mins.append(rt["min"])
                if rt.get("km"):
                    intl_kms.append(rt["km"])

        tot = dom_cnt + intl_cnt
        hub_rows.append({
            "iata": iata,
            "name_cn": name_cn,
            "region": region,
            "country": ap["country"],
            "coord": [round(float(ap["longitude"]), 4), round(float(ap["latitude"]), 4)],
            "total_dests": tot,
            "domestic_dests": dom_cnt,
            "intl_dests": intl_cnt,
            "intl_share_pct": round(intl_cnt / tot * 100, 1) if tot else 0,
            "intl_countries": len(intl_countries),
            "total_airlines": len(carriers_all),
            "intl_airlines": len(intl_carriers),
            "avg_intl_min": round(sum(intl_mins) / len(intl_mins), 0) if intl_mins else 0,
            "avg_intl_km": round(sum(intl_kms) / len(intl_kms), 0) if intl_kms else 0,
        })

    hub_rows.sort(key=lambda x: -x["intl_dests"])
    with open(os.path.join(OUT_DIR, "global_hubs_vs_china_benchmark.json"), "w", encoding="utf-8") as f:
        json.dump(hub_rows, f, ensure_ascii=False, indent=2)

    print("\n=== 全球 24 大超级枢纽国际通达度横评（同源全球库 Jonty/airline-route-data）===")
    print(f"{'机场':<14} {'区域':<8} {'总航点':>5} {'国内':>5} {'国际':>5} {'国际占比':>7} {'通达国':>5} {'国际航司':>6} {'均飞(分)':>7}")
    for h in hub_rows:
        print(f"{h['name_cn']}({h['iata']})  {h['region']:<7} {h['total_dests']:>5} {h['domestic_dests']:>5} {h['intl_dests']:>5} {h['intl_share_pct']:>6.1f}% {h['intl_countries']:>5} {h['intl_airlines']:>6} {int(h['avg_intl_min']):>7}")

    # 2. Country-Level Structural Comparison
    ctry_rows = []
    for cc, cname in COUNTRY_BENCHMARK_LIST:
        aps = [a for a in db.values() if a.get("country_code") == cc]
        intl_aps = []
        for a in aps:
            ic = 0
            for rt in a.get("routes", []):
                dst = db.get(rt["iata"])
                if dst and dst["country_code"] != cc:
                    ic += 1
            if ic > 0:
                intl_aps.append((a["iata"], ic))
        intl_aps.sort(key=lambda x: -x[1])
        tot_intl_links = sum(x[1] for x in intl_aps)
        top3_links = sum(x[1] for x in intl_aps[:3])
        ctry_rows.append({
            "cc": cc,
            "country_cn": cname,
            "total_airports_in_db": len(aps),
            "intl_active_airports": len(intl_aps),
            "intl_airport_ratio_pct": round(len(intl_aps) / len(aps) * 100, 1) if aps else 0,
            "avg_intl_dests_per_intl_ap": round(tot_intl_links / len(intl_aps), 1) if intl_aps else 0,
            "top3_hubs": [f"{k}({v})" for k, v in intl_aps[:3]],
            "top3_intl_share_pct": round(top3_links / tot_intl_links * 100, 1) if tot_intl_links else 0,
        })

    with open(os.path.join(OUT_DIR, "china_vs_europe_country_comparison.json"), "w", encoding="utf-8") as f:
        json.dump(ctry_rows, f, ensure_ascii=False, indent=2)

    print("\n=== 中欧美日韩 10 国机场国际化结构横评 ===")
    for c in ctry_rows:
        print(f"{c['country_cn']:<6}: 机场{c['total_airports_in_db']:>3}座 | 有国际线{c['intl_active_airports']:>2}座({c['intl_airport_ratio_pct']:>4.1f}%) | 场均国际点{c['avg_intl_dests_per_intl_ap']:>4.1f} | Top3占比{c['top3_intl_share_pct']:>4.1f}% | Top3: {', '.join(c['top3_hubs'])}")

    # 3. China Mainland <-> Europe (excl. Russia/Belarus) Direct Corridor Anatomy
    cn_eu_routes = []
    cn_only = 0
    eu_only = 0
    both_fly = 0
    cn_carrier_links = 0
    eu_carrier_links = 0

    for iata, ap in db.items():
        if ap.get("country_code") != "CN":
            continue
        for rt in ap.get("routes", []):
            dst = db.get(rt["iata"])
            if not dst or dst.get("country_code") not in EURO_COUNTRIES_WEST_CENTRAL:
                continue
            carriers = rt.get("carriers", [])
            cn_cs = [c["name"] for c in carriers if c["iata"] in CN_CARRIER_CODES]
            eu_cs = [c["name"] for c in carriers if c["iata"] not in CN_CARRIER_CODES]
            cn_carrier_links += len(cn_cs)
            eu_carrier_links += len(eu_cs)
            if cn_cs and eu_cs:
                dom = "both"
                both_fly += 1
            elif cn_cs:
                dom = "cn_only"
                cn_only += 1
            else:
                dom = "eu_only"
                eu_only += 1
            cn_eu_routes.append({
                "from_iata": iata,
                "from_city": ap["city_name"],
                "from_coord": [round(float(ap["longitude"]), 4), round(float(ap["latitude"]), 4)],
                "to_iata": rt["iata"],
                "to_city": dst["city_name"],
                "to_country": dst["country"],
                "to_cc": dst["country_code"],
                "to_coord": [round(float(dst["longitude"]), 4), round(float(dst["latitude"]), 4)],
                "km": rt.get("km", 0),
                "min": rt.get("min", 0),
                "dominance": dom,
                "cn_carriers": cn_cs,
                "eu_carriers": eu_cs,
            })

    cn_eu_summary = {
        "total_city_pairs": len(cn_eu_routes),
        "cn_only_pairs": cn_only,
        "both_fly_pairs": both_fly,
        "eu_only_pairs": eu_only,
        "cn_carrier_route_links": cn_carrier_links,
        "eu_carrier_route_links": eu_carrier_links,
        "cn_carrier_share_pct": round(cn_carrier_links / max(1, cn_carrier_links + eu_carrier_links) * 100, 1),
        "routes": sorted(cn_eu_routes, key=lambda x: (x["dominance"], x["from_iata"], x["to_iata"])),
    }
    with open(os.path.join(OUT_DIR, "china_europe_corridor_routes.json"), "w", encoding="utf-8") as f:
        json.dump(cn_eu_summary, f, ensure_ascii=False, indent=2)

    print("\n=== 中欧直飞走廊（中国内地 ↔ 欧洲32国，不含俄白）实测垄断度 ===")
    print(f"总直飞航线对: {len(cn_eu_routes)} 条 | 中方独家直飞: {cn_only} 条 ({cn_only/max(1,len(cn_eu_routes))*100:.1f}%) | 中欧共飞: {both_fly} 条 | 欧方独家: {eu_only} 条")
    print(f"承运航司-航线对数: 中方 {cn_carrier_links} vs 欧方 {eu_carrier_links} -> 中方承运份额高达 {cn_eu_summary['cn_carrier_share_pct']}%！")


if __name__ == "__main__":
    main()
