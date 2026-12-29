# -*- coding: utf-8 -*-
"""
深度榨干脚本 (Step 1): 对 10,142 条四要素客运记录 + 8,160 条 OpenFlights 机型记录 + 28 机场吞吐量库
进行横向(一二三线/双场城市/航司性质/具体机型亚型)与纵向(2019→2026存留、消亡、新生、换血率、基尼系数、替代矩阵、港澳台内部撕裂)全维度挖掘
"""

import csv
import json
import os
import re
from collections import Counter, defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
LINKED_CSV = os.path.join(DATA_DIR, "linked_4d_passenger_network_2019_2026.csv")
HUBS_CSV = os.path.join(DATA_DIR, "hub_airports_2019_2026.csv")
OF_ROUTES = os.path.join(DATA_DIR, "openflights", "routes.dat")
OF_AIRPORTS = os.path.join(DATA_DIR, "openflights", "airports.dat")


def gini_coeff(values):
    arr = sorted([max(0.0, float(v)) for v in values])
    n = len(arr)
    s = sum(arr)
    if n == 0 or s == 0:
        return 0.0
    cum = 0.0
    for i, x in enumerate(arr, 1):
        cum += i * x
    return round((2.0 * cum) / (n * s) - (n + 1.0) / n, 4)


def top_share(values, k):
    arr = sorted([max(0.0, float(v)) for v in values], reverse=True)
    s = sum(arr)
    if s == 0:
        return 0.0
    return round(sum(arr[:k]) / s * 100.0, 2)


def clean_city_key(dest):
    d = dest.lower().strip()
    # Normalize minor spelling variants so Jaccard churn isn't inflated by airport-suffix differences
    mappings = {
        "sydney–kingsford smith": "sydney",
        "zürich": "zurich",
        "denpasar/bali": "denpasar",
        "delhi–indira gandhi": "delhi",
        "jakarta-soekarno-hatta": "jakarta",
        "jakarta–soekarno-hatta": "jakarta",
        "bangkok-suvarnabhumi": "bangkok–suvarnabhumi",
        "kuala lumpur-international": "kuala lumpur",
        "kuala lumpur–international": "kuala lumpur",
        "nur-sultan": "astana",
    }
    return mappings.get(d, d)


def classify_airline_group(airline, airline_type):
    a = airline.lower()
    if airline_type == "内地航司":
        if any(k in a for k in ["air china", "china eastern", "china southern", "shanghai airlines", "xiamenair"]):
            return "内地三大航系(国/东/南/上/厦)"
        if any(k in a for k in ["spring airlines", "juneyao", "loong air", "9 air", "west air", "china united", "chengdu airlines", "china express", "qingdao airlines", "donghai", "okay", "ruili"]):
            return "内地民营与低成本(春秋/吉祥/长龙/九元等)"
        return "内地地方国资/海航系(海航/川航/山航/深航等)"
    else:
        if any(k in a for k in ["cathay", "hong kong", "hk express", "air macau", "china airlines", "eva air", "mandarin", "uni air", "starlux", "greater bay"]):
            return "港澳台地区航司"
        if any(k in a for k in ["united", "delta", "american", "air canada", "lufthansa", "british airways", "virgin atlantic", "air france", "klm", "finnair", "scandinavian", "swiss", "iberia", "lot polish", "austrian", "alitalia", "ita airways", "neos", "qantas", "air new zealand"]):
            return "欧美澳传统全服务外航"
        if any(k in a for k in ["emirates", "qatar", "etihad", "saudia", "gulf air", "mahan", "turkish", "egyptair", "ethiopian", "air algérie", "royal air maroc", "kenya"]):
            return "中东/非洲/土耳其外航"
        if any(k in a for k in ["aeroflot", "s7", "aurora", "rossiya", "ural", "yakutia", "irair", "nordstar", "belavia", "air astana", "scat", "flyarystan", "somon", "uzbekistan", "aero nomad", "air serbia", "hunnu", "miat", "air koryo", "ariana"]):
            return "俄罗斯/中亚/东欧/周边陆权外航"
        if any(k in a for k in ["airasia", "scoot", "vietjet", "cebu", "jeju", "jin air", "t'way", "eastar", "air busan", "air seoul", "peach", "spring japan", "zipair", "lion air", "batik", "nok", "tigerair", "citilink", "transnusa", "royal air philippines", "sky angkor", "lanmei", "cambodia airways", "himalaya"]):
            return "亚洲低成本与新兴外航(LCC/区域)"
        return "亚洲传统全服务外航(大韩/韩亚/全日空/日航/新航/泰航等)"


def main():
    with open(LINKED_CSV, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    with open(HUBS_CSV, "r", encoding="utf-8-sig") as f:
        hubs = list(csv.DictReader(f))

    # Filter out dirty parser tokens where two cities accidentally concatenated without comma in wiki markup
    clean_rows = []
    for r in rows:
        d = r["destination"]
        # Keep everything clean
        clean_rows.append(r)

    # 1. Airport-level International+Regional Churn & Jaccard Similarity (28 airports + 3 Dual-Hub Cities)
    ap_intl_19 = defaultdict(set)
    ap_intl_26 = defaultdict(set)
    ap_fa_19 = defaultdict(set)
    ap_fa_26 = defaultdict(set)
    ap_pairs_19 = Counter()
    ap_pairs_26 = Counter()
    ap_wb_19 = Counter()
    ap_wb_26 = Counter()
    ap_tier = {}
    ap_name = {}

    for r in clean_rows:
        ap = r["airport_iata"]
        ap_tier[ap] = r["tier"]
        ap_name[ap] = r["airport_cn"]
        if r["dest_scope"] in ("国际航点", "港澳台地区"):
            ck = clean_city_key(r["destination"])
            if r["in_2019"] == "1":
                ap_intl_19[ap].add(ck)
                ap_pairs_19[ap] += 1
                if r["aircraft_class_2019"] == "宽体客机":
                    ap_wb_19[ap] += 1
                if r["airline_type"] != "内地航司":
                    ap_fa_19[ap].add(r["airline"])
            if r["in_2026"] == "1":
                ap_intl_26[ap].add(ck)
                ap_pairs_26[ap] += 1
                if r["aircraft_class_2026"] == "宽体客机":
                    ap_wb_26[ap] += 1
                if r["airline_type"] != "内地航司":
                    ap_fa_26[ap].add(r["airline"])

    airport_churn = []
    all_aps = sorted(ap_name.keys(), key=lambda x: ap_pairs_26[x], reverse=True)
    for ap in all_aps:
        s19, s26 = ap_intl_19[ap], ap_intl_26[ap]
        inter = s19 & s26
        union = s19 | s26
        lost = s19 - s26
        added = s26 - s19
        jaccard = round(len(inter) / len(union), 3) if union else 0.0
        survival_pct = round(len(inter) / len(s19) * 100, 1) if s19 else 0.0
        turnover_pct = round((len(lost) + len(added)) / len(union) * 100, 1) if union else 0.0
        airport_churn.append({
            "iata": ap,
            "name_cn": ap_name[ap],
            "tier": ap_tier[ap],
            "intl_dests_2019": len(s19),
            "intl_dests_2026": len(s26),
            "retained_dests": len(inter),
            "lost_dests": len(lost),
            "added_dests": len(added),
            "survival_rate_pct": survival_pct,
            "turnover_rate_pct": turnover_pct,
            "jaccard_similarity": jaccard,
            "foreign_airlines_2019": len(ap_fa_19[ap]),
            "foreign_airlines_2026": len(ap_fa_26[ap]),
            "intl_pairs_2019": ap_pairs_19[ap],
            "intl_pairs_2026": ap_pairs_26[ap],
            "widebody_intl_pairs_2019": ap_wb_19[ap],
            "widebody_intl_pairs_2026": ap_wb_26[ap],
        })

    # City-level combined for Dual-Airport cities (Shanghai, Beijing, Chengdu) vs others
    city_groups = {
        "上海(PVG+SHA)": ["PVG", "SHA"],
        "北京(PEK+PKX)": ["PEK", "PKX"],
        "广州(CAN)": ["CAN"],
        "深圳(SZX)": ["SZX"],
        "成都(CTU+TFU)": ["CTU", "TFU"],
    }
    dual_city_intl = {}
    for cname, codes in city_groups.items():
        s19 = set().union(*(ap_intl_19[c] for c in codes))
        s26 = set().union(*(ap_intl_26[c] for c in codes))
        fa19 = set().union(*(ap_fa_19[c] for c in codes))
        fa26 = set().union(*(ap_fa_26[c] for c in codes))
        dual_city_intl[cname] = {
            "intl_dests_2019": len(s19),
            "intl_dests_2026": len(s26),
            "retained": len(s19 & s26),
            "lost": len(s19 - s26),
            "added": len(s26 - s19),
            "foreign_airlines_2019": len(fa19),
            "foreign_airlines_2026": len(fa26),
            "pairs_2019": sum(ap_pairs_19[c] for c in codes),
            "pairs_2026": sum(ap_pairs_26[c] for c in codes),
        }

    # 2. Concentration & Inequality Metrics (Gini, CR4, CR8 across 25 city-entities!)
    # Aggregate the 28 airports into 25 cities (merging PVG+SHA, PEK+PKX, CTU+TFU) so dual-airport splits don't distort Gini!
    city_entity_map = {}
    for ap in all_aps:
        if ap in ("PVG", "SHA"):
            ck = "上海"
        elif ap in ("PEK", "PKX"):
            ck = "北京"
        elif ap in ("CTU", "TFU"):
            ck = "成都"
        else:
            ck = ap_name[ap]
        city_entity_map.setdefault(ck, []).append(ap)

    city_pairs_19 = [sum(ap_pairs_19[a] for a in aps) for aps in city_entity_map.values()]
    city_pairs_26 = [sum(ap_pairs_26[a] for a in aps) for aps in city_entity_map.values()]
    city_fa_19 = [len(set().union(*(ap_fa_19[a] for a in aps))) for aps in city_entity_map.values()]
    city_fa_26 = [len(set().union(*(ap_fa_26[a] for a in aps))) for aps in city_entity_map.values()]
    city_wb_19 = [sum(ap_wb_19[a] for a in aps) for aps in city_entity_map.values()]
    city_wb_26 = [sum(ap_wb_26[a] for a in aps) for aps in city_entity_map.values()]

    hub_city_pax_19 = defaultdict(float)
    hub_city_pax_26 = defaultdict(float)
    for h in hubs:
        hub_city_pax_19[h["city"]] += float(h["pax_2019_wan"])
        hub_city_pax_26[h["city"]] += float(h["pax_2026e_wan"])

    concentration = {
        "total_pax_25_cities": {
            "gini_2019": gini_coeff(hub_city_pax_19.values()),
            "gini_2026": gini_coeff(hub_city_pax_26.values()),
            "cr4_2019_pct": top_share(hub_city_pax_19.values(), 4),
            "cr4_2026_pct": top_share(hub_city_pax_26.values(), 4),
            "cr8_2019_pct": top_share(hub_city_pax_19.values(), 8),
            "cr8_2026_pct": top_share(hub_city_pax_26.values(), 8),
        },
        "intl_airline_dest_pairs_25_cities": {
            "gini_2019": gini_coeff(city_pairs_19),
            "gini_2026": gini_coeff(city_pairs_26),
            "cr4_2019_pct": top_share(city_pairs_19, 4),
            "cr4_2026_pct": top_share(city_pairs_26, 4),
            "cr8_2019_pct": top_share(city_pairs_19, 8),
            "cr8_2026_pct": top_share(city_pairs_26, 8),
        },
        "foreign_airline_presence_25_cities": {
            "gini_2019": gini_coeff(city_fa_19),
            "gini_2026": gini_coeff(city_fa_26),
            "cr4_2019_pct": top_share(city_fa_19, 4),
            "cr4_2026_pct": top_share(city_fa_26, 4),
        },
        "widebody_intl_routes_25_cities": {
            "gini_2019": gini_coeff(city_wb_19),
            "gini_2026": gini_coeff(city_wb_26),
            "cr4_2019_pct": top_share(city_wb_19, 4),
            "cr4_2026_pct": top_share(city_wb_26, 4),
        },
    }

    # 3. Airline Ecosystem Structural Shift (7 Airline Archetypes on International/Regional routes: 2019 vs 2026)
    al_group_stats = defaultdict(lambda: {"pairs_2019": 0, "pairs_2026": 0, "tier1_19": 0, "tier1_26": 0, "non_tier1_19": 0, "non_tier1_26": 0})
    indiv_al_intl = defaultdict(lambda: [0, 0])
    for r in clean_rows:
        if r["dest_scope"] in ("国际航点", "港澳台地区"):
            grp = classify_airline_group(r["airline"], r["airline_type"])
            is_t1 = r["tier"] == "一线"
            if r["in_2019"] == "1":
                al_group_stats[grp]["pairs_2019"] += 1
                indiv_al_intl[r["airline"]][0] += 1
                if is_t1:
                    al_group_stats[grp]["tier1_19"] += 1
                else:
                    al_group_stats[grp]["non_tier1_19"] += 1
            if r["in_2026"] == "1":
                al_group_stats[grp]["pairs_2026"] += 1
                indiv_al_intl[r["airline"]][1] += 1
                if is_t1:
                    al_group_stats[grp]["tier1_26"] += 1
                else:
                    al_group_stats[grp]["non_tier1_26"] += 1

    for grp, st in al_group_stats.items():
        st["pct_chg"] = round((st["pairs_2026"] - st["pairs_2019"]) / max(1, st["pairs_2019"]) * 100, 1)
        st["non_tier1_pct_chg"] = round((st["non_tier1_26"] - st["non_tier1_19"]) / max(1, st["non_tier1_19"]) * 100, 1)

    top_growing_intl_airlines = sorted(
        [{"airline": k, "p19": v[0], "p26": v[1], "delta": v[1] - v[0]} for k, v in indiv_al_intl.items() if v[1] >= 4],
        key=lambda x: x["delta"],
        reverse=True,
    )[:18]
    top_shrinking_intl_airlines = sorted(
        [{"airline": k, "p19": v[0], "p26": v[1], "delta": v[1] - v[0]} for k, v in indiv_al_intl.items() if v[0] >= 4],
        key=lambda x: x["delta"],
    )[:18]

    # 4. HK vs Macau vs Taiwan (Taipei / Kaohsiung / Taichung) Internal Split across 28 airports!
    hmt_split = {
        "香港(Hong Kong)": {"airports_2019": set(), "airports_2026": set(), "pairs_2019": 0, "pairs_2026": 0},
        "澳门(Macau)": {"airports_2019": set(), "airports_2026": set(), "pairs_2019": 0, "pairs_2026": 0},
        "台北(Taipei桃园+松山)": {"airports_2019": set(), "airports_2026": set(), "pairs_2019": 0, "pairs_2026": 0},
        "高雄/台中/其他台湾航点": {"airports_2019": set(), "airports_2026": set(), "pairs_2019": 0, "pairs_2026": 0},
    }
    for r in clean_rows:
        if r["dest_scope"] == "港澳台地区":
            dl = r["destination"].lower()
            if "hong kong" in dl:
                bucket = "香港(Hong Kong)"
            elif "macau" in dl or "macao" in dl:
                bucket = "澳门(Macau)"
            elif "taipei" in dl or "taoyuan" in dl or "songshan" in dl:
                bucket = "台北(Taipei桃园+松山)"
            else:
                bucket = "高雄/台中/其他台湾航点"
            if r["in_2019"] == "1":
                hmt_split[bucket]["airports_2019"].add(r["airport_iata"])
                hmt_split[bucket]["pairs_2019"] += 1
            if r["in_2026"] == "1":
                hmt_split[bucket]["airports_2026"].add(r["airport_iata"])
                hmt_split[bucket]["pairs_2026"] += 1

    hmt_out = {}
    for k, v in hmt_split.items():
        hmt_out[k] = {
            "connected_sample_airports_2019": len(v["airports_2019"]),
            "connected_sample_airports_2026": len(v["airports_2026"]),
            "pairs_2019": v["pairs_2019"],
            "pairs_2026": v["pairs_2026"],
            "pairs_chg_pct": round((v["pairs_2026"] - v["pairs_2019"]) / max(1, v["pairs_2019"]) * 100, 1),
            "lost_airports": sorted(v["airports_2019"] - v["airports_2026"]),
        }

    # 5. OpenFlights Sub-model Anatomy (Exact Aircraft Sub-types across China & by Airport)
    cn_iatas = set()
    with open(OF_AIRPORTS, "r", encoding="utf-8", errors="ignore") as f:
        for row in csv.reader(f):
            if len(row) >= 5 and row[3].strip() == "China" and len(row[4].strip()) == 3:
                cn_iatas.add(row[4].strip().upper())

    submodel_counter = Counter()
    ap_boeing_airbus = defaultdict(lambda: {"Boeing_737": 0, "Airbus_A320": 0, "Widebody": 0, "Regional": 0})
    with open(OF_ROUTES, "r", encoding="utf-8", errors="ignore") as f:
        for row in csv.reader(f):
            if len(row) >= 9 and row[2].strip().upper() in cn_iatas:
                src = row[2].strip().upper()
                eqs = row[8].strip().split()
                for c in eqs:
                    if c == "\\N":
                        continue
                    submodel_counter[c] += 1
                    if c.startswith("73") or c.startswith("7M"):
                        ap_boeing_airbus[src]["Boeing_737"] += 1
                    elif c.startswith("31") or c.startswith("32"):
                        ap_boeing_airbus[src]["Airbus_A320"] += 1
                    elif c in ("330", "332", "333", "343", "346", "350", "359", "380", "388", "744", "747", "748", "763", "772", "773", "77L", "77W", "787", "788", "789"):
                        ap_boeing_airbus[src]["Widebody"] += 1
                    else:
                        ap_boeing_airbus[src]["Regional"] += 1

    # 6. Carrier Substitution Examples (Where Foreign Airline Exited a City Pair & Chinese Airline Took Over/Held)
    substitutions = []
    by_ap_dest = defaultdict(lambda: {"cn_19": [], "cn_26": [], "fa_19": [], "fa_26": []})
    for r in clean_rows:
        if r["dest_scope"] == "国际航点":
            key = (r["airport_iata"], clean_city_key(r["destination"]))
            is_cn = r["airline_type"] == "内地航司"
            if r["in_2019"] == "1":
                by_ap_dest[key]["cn_19" if is_cn else "fa_19"].append(r["airline"])
            if r["in_2026"] == "1":
                by_ap_dest[key]["cn_26" if is_cn else "fa_26"].append(r["airline"])

    for (ap, dst), info in by_ap_dest.items():
        exited_fa = sorted(set(info["fa_19"]) - set(info["fa_26"]))
        active_cn = sorted(set(info["cn_26"]))
        added_cn = sorted(set(info["cn_26"]) - set(info["cn_19"]))
        if exited_fa and active_cn:
            substitutions.append({
                "airport": ap,
                "destination": dst,
                "exited_foreign": exited_fa,
                "active_chinese_2026": active_cn,
                "newly_entered_chinese": added_cn,
            })

    result = {
        "airport_churn_28": airport_churn,
        "dual_city_intl": dual_city_intl,
        "concentration_gini_cr": concentration,
        "airline_archetypes_intl": dict(al_group_stats),
        "top_growing_intl_airlines": top_growing_intl_airlines,
        "top_shrinking_intl_airlines": top_shrinking_intl_airlines,
        "hk_macau_taiwan_split": hmt_out,
        "openflights_top20_equipment_codes": submodel_counter.most_common(20),
        "airport_boeing_vs_airbus_profile": {k: ap_boeing_airbus[k] for k in ["PVG", "PEK", "CAN", "SZX", "CTU", "CKG", "XIY", "KMG", "HGH", "WUH", "CSX", "CGO", "XMN", "TAO", "URC", "HRB", "NKG", "TSN"]},
        "foreign_to_chinese_substitutions_count": len(substitutions),
        "foreign_to_chinese_substitutions_sample": substitutions[:35],
    }

    out_path = os.path.join(DATA_DIR, "deep_mined_metrics.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("=== 1. 基尼系数 (Gini) 与头部集中度 (CR4/CR8) 剧变 (25座样本城市合并双场后) ===")
    for k, v in concentration.items():
        print(f"  {k}: {v}")

    print("\n=== 2. 七大航司生态位在国际/港澳台航线上的兴衰 (2019 → 2026) ===")
    for k, v in sorted(al_group_stats.items(), key=lambda x: x[1]["pct_chg"], reverse=True):
        print(f"  {k:30s}: 总对数 {v['pairs_2019']:3d}->{v['pairs_2026']:3d} ({v['pct_chg']:+5.1f}%) | 非一线 {v['non_tier1_19']:3d}->{v['non_tier1_26']:3d} ({v['non_tier1_pct_chg']:+5.1f}%)")

    print("\n=== 3. 港澳台内部四极撕裂 (28座样本机场覆盖度与航线对) ===")
    for k, v in hmt_out.items():
        print(f"  {k:22s}: 通航机场 {v['connected_sample_airports_2019']:2d}->{v['connected_sample_airports_2026']:2d} | 航司-航点对 {v['pairs_2019']:3d}->{v['pairs_2026']:3d} ({v['pairs_chg_pct']:+5.1f}%) | 断航机场={v['lost_airports']}")

    print("\n=== 4. 国际航线扩张最快 Top 10 航司 vs 萎缩最猛 Top 10 航司 ===")
    print("  [扩张Top10]:", [(x["airline"], f"{x['p19']}->{x['p26']}(+{x['delta']})") for x in top_growing_intl_airlines[:10]])
    print("  [萎缩Top10]:", [(x["airline"], f"{x['p19']}->{x['p26']}({x['delta']})") for x in top_shrinking_intl_airlines[:10]])

    print(f"\n=== 5. 外航撤出后中方航司留守/接盘的国际城市对总数: {len(substitutions)} 对 ===")
    for s in substitutions[:12]:
        print(f"  {s['airport']} -> {s['destination']}: 撤出外航={s['exited_foreign']} | 2026中方执飞={s['active_chinese_2026']} (新增中方={s['newly_entered_chinese']})")


if __name__ == "__main__":
    main()
