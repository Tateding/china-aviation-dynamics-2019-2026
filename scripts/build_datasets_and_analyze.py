# -*- coding: utf-8 -*-
"""
2019 vs 2026 中国内地民航航班与航线网络结构动态对比：数据库构建与量化分析脚本
数据基准来源：
1. 中国民航局 (CAAC)《2019年民航行业发展统计公报》《2019年民航机场生产统计公报》
2. 中国民航局 (CAAC)《2025年民航行业发展统计公报》《2025年全国民用运输机场生产统计公报》
3. 交通运输部 / 中国民航局《2026年11月份主要生产指标统计》（2026年1-11月实绩及全年测算）
4. 中国民航局 2019夏秋、2019/20冬春、2026夏秋、2026/27冬春航季官方航班计划
5. 航班管家 (DAST)、飞常准 (VariFlight)、OAG、Cirium 2019-2026 国际分区域恢复率及核心机场CADAS统计
6. OurAirports 全球开源机场地理数据库 (ourairports.csv)
"""

import csv
import json
import math
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_OA_PATH = os.path.join(BASE_DIR, "data", "raw", "ourairports.csv")
DATA_DIR = os.path.join(BASE_DIR, "data")
WEB_DIR = os.path.join(BASE_DIR, "web")
VENDOR_DIR = os.path.join(WEB_DIR, "vendor")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(WEB_DIR, exist_ok=True)


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.asin(math.sqrt(a)), 1)


def load_ourairports():
    by_iata = {}
    cn_airports = []
    with open(RAW_OA_PATH, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            iata = (row.get("iata_code") or "").strip().upper()
            if not iata or len(iata) != 3:
                continue
            atype = row.get("type", "")
            if atype == "closed":
                continue
            try:
                lat = round(float(row["latitude_deg"]), 5)
                lon = round(float(row["longitude_deg"]), 5)
            except (ValueError, KeyError):
                continue
            elev = row.get("elevation_ft") or ""
            rec = {
                "iata": iata,
                "icao": (row.get("icao_code") or row.get("ident") or "").strip(),
                "name_en": row.get("name", "").strip(),
                "type": atype,
                "lat": lat,
                "lon": lon,
                "elevation_ft": elev,
                "iso_country": row.get("iso_country", "").strip(),
                "iso_region": row.get("iso_region", "").strip(),
                "municipality": row.get("municipality", "").strip(),
                "scheduled_service": row.get("scheduled_service", "").strip(),
            }
            # Prefer large_airport > medium_airport > small_airport if duplicate IATA
            rank = {"large_airport": 3, "medium_airport": 2, "small_airport": 1}.get(atype, 0)
            prev_rank = {"large_airport": 3, "medium_airport": 2, "small_airport": 1}.get(
                by_iata.get(iata, {}).get("type", ""), -1
            )
            if rank >= prev_rank:
                by_iata[iata] = rec
            if rec["iso_country"] == "CN" and rank >= 1:
                cn_airports.append(rec)

    # Deduplicate cn_airports by IATA
    cn_unique = sorted({a["iata"]: a for a in cn_airports}.values(), key=lambda x: x["iata"])
    out_cn_csv = os.path.join(DATA_DIR, "cn_airports_ourairports.csv")
    with open(out_cn_csv, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(cn_unique[0].keys()))
        writer.writeheader()
        writer.writerows(cn_unique)
    print(f"Exported {len(cn_unique)} Mainland China IATA airports -> {out_cn_csv}")
    return by_iata, cn_unique


def write_csv_and_json(filename_stem, rows):
    csv_path = os.path.join(DATA_DIR, f"{filename_stem}.csv")
    json_path = os.path.join(DATA_DIR, f"{filename_stem}.json")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    print(f"Saved {filename_stem}: {len(rows)} rows")


def build_macro_dataset():
    macro = [
        # 一、官方航季计划航班量对比（每周计划班次）
        {
            "dimension": "夏秋航季计划",
            "metric": "全国客货运总计划航班(班/周)",
            "unit": "班/周",
            "val_2019": 96997,
            "val_2025": 120800,
            "val_2026": 121013,
            "pct_2026_vs_2019": round((121013 - 96997) / 96997 * 100, 1),
            "source": "民航局2019/2026夏秋航季航班计划",
            "insight": "总时刻池较2019扩容24.8%，但大量增量投向西部干支与全货机",
        },
        {
            "dimension": "夏秋航季计划",
            "metric": "国内客运计划航班(不含港澳台,班/周)",
            "unit": "班/周",
            "val_2019": 71772,
            "val_2025": 97200,
            "val_2026": 97428,
            "pct_2026_vs_2019": round((97428 - 71772) / 71772 * 100, 1),
            "source": "民航局2019/2026夏秋航季航班计划",
            "insight": "计划时刻+35.7%，但平淡季实际执行率下降（实际客运航班增约18%-22%）",
        },
        {
            "dimension": "夏秋航季计划",
            "metric": "国际客运计划航班(中外合计,班/周)",
            "unit": "班/周",
            "val_2019": 17524,
            "val_2025": 15675,
            "val_2026": 15863,
            "pct_2026_vs_2019": round((15863 - 17524) / 17524 * 100, 1),
            "source": "民航局2019/2026夏秋航季航班计划",
            "insight": "计划客运仍低于2019年9.5%；叠加取消率后实际执行约为2019的86%",
        },
        {
            "dimension": "夏秋航季计划",
            "metric": "国际全货运计划航班(中外合计,班/周)",
            "unit": "班/周",
            "val_2019": 2056,
            "val_2025": 4999,
            "val_2026": 5184,
            "pct_2026_vs_2019": round((5184 - 2056) / 2056 * 100, 1),
            "source": "民航局2019/2026夏秋航季航班计划",
            "insight": "跨境电商出海推动国际货运航班暴涨+152.1%，造成“国际总航班超2019”的统计错觉",
        },
        {
            "dimension": "冬春航季计划",
            "metric": "全国客货运总计划航班(班/周)",
            "unit": "班/周",
            "val_2019": 96239,
            "val_2025": 115400,
            "val_2026": 116066,
            "pct_2026_vs_2019": round((116066 - 96239) / 96239 * 100, 1),
            "source": "民航局2019/20与2026/27冬春航季计划",
            "insight": "2026/27冬春航季总计划较2019/20冬春增长20.6%",
        },
        {
            "dimension": "冬春航季计划",
            "metric": "国内客运计划航班(不含港澳台,班/周)",
            "unit": "班/周",
            "val_2019": 70640,
            "val_2025": 91200,
            "val_2026": 91454,
            "pct_2026_vs_2019": round((91454 - 70640) / 70640 * 100, 1),
            "source": "民航局2019/20与2026/27冬春航季计划",
            "insight": "骨干网航班占比59.5%，国际枢纽相关国内航班占比64.7%",
        },
        {
            "dimension": "冬春航季计划",
            "metric": "国际客运计划航班(中外合计,班/周)",
            "unit": "班/周",
            "val_2019": 18230,
            "val_2025": 16100,
            "val_2026": 16654,
            "pct_2026_vs_2019": round((16654 - 18230) / 18230 * 100, 1),
            "source": "民航局2019/20与2026/27冬春航季计划",
            "insight": "较2019/20冬春仍少1,576班/周(-8.6%)，其中十大国际枢纽集中度飙升至70.8%",
        },
        {
            "dimension": "冬春航季计划",
            "metric": "国际全货运计划航班(中外合计,班/周)",
            "unit": "班/周",
            "val_2019": 1968,
            "val_2025": 4950,
            "val_2026": 5158,
            "pct_2026_vs_2019": round((5158 - 1968) / 1968 * 100, 1),
            "source": "民航局2019/20与2026/27冬春航季计划",
            "insight": "冬春国际货运航班较2019激增162.1%",
        },
        # 二、机场实际吞吐量与起降架次（含中外航司全口径）
        {
            "dimension": "机场生产公报(全口径)",
            "metric": "全国机场旅客吞吐量(万人次)",
            "unit": "万人次",
            "val_2019": 135162.9,
            "val_2025": 152904.6,
            "val_2026": 155100.0,
            "pct_2026_vs_2019": round((155100.0 - 135162.9) / 135162.9 * 100, 1),
            "source": "2019/2025机场生产公报及2026年1-11月交通部数据测算",
            "insight": "2025创15.29亿新高，2026年1-11月客运增速放缓至+1.0%，进入高位平台期",
        },
        {
            "dimension": "机场生产公报(全口径)",
            "metric": "全国机场国际航线旅客吞吐量(万人次)",
            "unit": "万人次",
            "val_2019": 13935.5,
            "val_2025": 11779.6,
            "val_2026": 12320.0,
            "pct_2026_vs_2019": round((12320.0 - 13935.5) / 13935.5 * 100, 1),
            "source": "2019/2025机场生产公报及2026年1-11月(+4.4%)测算",
            "insight": "中外航司合计的机场真实国际客流仅恢复至2019的88.4%，仍缺口约1615万人次！",
        },
        {
            "dimension": "机场生产公报(全口径)",
            "metric": "全国机场港澳台地区旅客吞吐量(万人次)",
            "unit": "万人次",
            "val_2019": 2785.0,
            "val_2025": 2121.2,
            "val_2026": 2235.0,
            "pct_2026_vs_2019": round((2235.0 - 2785.0) / 2785.0 * 100, 1),
            "source": "2019/2025机场生产公报及2026年1-11月(+5.4%)测算",
            "insight": "受两岸航线航点限制及香港中转分流影响，港澳台吞吐量仍低19.7%",
        },
        {
            "dimension": "机场生产公报(全口径)",
            "metric": "全国机场运输起降架次(万架次)",
            "unit": "万架次",
            "val_2019": 986.8,
            "val_2025": 1086.6,
            "val_2026": 1096.0,
            "pct_2026_vs_2019": round((1096.0 - 986.8) / 986.8 * 100, 1),
            "source": "2019/2025机场生产公报及2026运行测算",
            "insight": "运输起降+11.1%慢于旅客增速(+14.8%)，反映单机大型化(宽体机/A321neo)与高客座率",
        },
        {
            "dimension": "机场生产公报(全口径)",
            "metric": "全国机场国际航线运输起降(万架次)",
            "unit": "万架次",
            "val_2019": 99.6,
            "val_2025": 89.4,
            "val_2026": 93.2,
            "pct_2026_vs_2019": round((93.2 - 99.6) / 99.6 * 100, 1),
            "source": "2019/2025机场生产公报及2026测算(含全货机)",
            "insight": "含暴涨的全货机后国际起降仍低6.4%；若剔除货机，国际客机起降较2019低约14%",
        },
        {
            "dimension": "机场生产公报(全口径)",
            "metric": "全国机场港澳台运输起降(万架次)",
            "unit": "万架次",
            "val_2019": 19.6,
            "val_2025": 14.5,
            "val_2026": 15.2,
            "pct_2026_vs_2019": round((15.2 - 19.6) / 19.6 * 100, 1),
            "source": "2019/2025机场生产公报及2026测算",
            "insight": "地区航线起降架次较2019减少22.4%",
        },
        # 三、境内航司承运口径 vs 外航份额反转
        {
            "dimension": "航司承运与份额",
            "metric": "境内航司旅客运输总量(万人次)",
            "unit": "万人次",
            "val_2019": 65993.4,
            "val_2025": 77014.7,
            "val_2026": 77850.0,
            "pct_2026_vs_2019": round((77850.0 - 65993.4) / 65993.4 * 100, 1),
            "source": "2019/2025行业发展公报及2026年1-11月(71660.3万,+1.0%)测算",
            "insight": "境内航司总客运量较2019增长18.0%，2026增速由修复期步入1%稳态期",
        },
        {
            "dimension": "航司承运与份额",
            "metric": "境内航司国际航线旅客运输量(万人次)",
            "unit": "万人次",
            "val_2019": 7425.4,
            "val_2025": 7969.7,
            "val_2026": 8320.0,
            "pct_2026_vs_2019": round((8320.0 - 7425.4) / 7425.4 * 100, 1),
            "source": "2019/2025行业发展公报及2026年1-11月(7607.4万,+4.4%)测算",
            "insight": "中方航司国际客流反超2019达+12.0%！主因中方吃下了欧美外航退出的市场份额",
        },
        {
            "dimension": "航司承运与份额",
            "metric": "国际客运航班中方航司市场份额(%)",
            "unit": "%",
            "val_2019": 58.9,
            "val_2025": 69.5,
            "val_2026": 70.4,
            "pct_2026_vs_2019": 11.5,
            "source": "航班管家DAST / 民航局航季中外航司配比",
            "insight": "中方份额从58.9%跃升至70.4%(+11.5pct)，外航份额从41.1%萎缩至29.6%，“去外航化”显著",
        },
        # 四、网络基础设施与航点结构（“国增城减、场增线减”）
        {
            "dimension": "网络拓扑结构",
            "metric": "境内颁证民用运输机场数(个)",
            "unit": "个",
            "val_2019": 238,
            "val_2025": 270,
            "val_2026": 273,
            "pct_2026_vs_2019": round((273 - 238) / 238 * 100, 1),
            "source": "民航局统计公报",
            "insight": "7年间新增35座运输机场（绝大多数为中西部/边疆支线及天府等新枢纽）",
        },
        {
            "dimension": "网络拓扑结构",
            "metric": "年吞吐量5000万级超级机场数(个)",
            "unit": "个",
            "val_2019": 5,
            "val_2025": 9,
            "val_2026": 9,
            "pct_2026_vs_2019": 80.0,
            "source": "民航机场生产统计公报",
            "insight": "由2019年5座(京沪广蓉深)扩容至9座(新增天府、大兴、萧山、虹桥、江北；双流回落)",
        },
        {
            "dimension": "网络拓扑结构",
            "metric": "我国航司定期航班航线总数(条)",
            "unit": "条",
            "val_2019": 5521,
            "val_2025": 5488,
            "val_2026": 5510,
            "pct_2026_vs_2019": -0.2,
            "source": "2019/2025行业发展统计公报",
            "insight": "机场增加35座，定期航线总数却未增长：大量低效支支直飞与二线洲际直飞被裁撤",
        },
        {
            "dimension": "网络拓扑结构",
            "metric": "我国航司国际定期通航国家数(个)",
            "unit": "个",
            "val_2019": 55,
            "val_2025": 65,
            "val_2026": 68,
            "pct_2026_vs_2019": round((68 - 55) / 55 * 100, 1),
            "source": "行业发展公报及2026航季公报(中外客货总通航达85-86国)",
            "insight": "“一带一路”中亚、中东、拉美、非洲、冰岛等新增通航国推动国家覆盖面扩大",
        },
        {
            "dimension": "网络拓扑结构",
            "metric": "我国航司国际定期通航海外城市数(个)",
            "unit": "个",
            "val_2019": 165,
            "val_2025": 147,
            "val_2026": 151,
            "pct_2026_vs_2019": round((151 - 165) / 165 * 100, 1),
            "source": "2019/2025行业发展公报及2026新开航点测算",
            "insight": "“国增城减”！美国、日本、欧洲、东南亚的海外二三线通航城市较2019净减14-18个",
        },
    ]
    write_csv_and_json("macro_comparison_2019_2026", macro)
    return macro


def build_hub_airports_dataset(oa_by_iata):
    # 28 representative Mainland airports across 3+7+N & regional/western archetypes
    raw_hubs = [
        # (iata, name_cn, city, tier_policy, pax_2019_w, pax_2025_w, pax_2026e_w, intl_share_2019, intl_share_2026, intercont_2019, intercont_2026, hsr_pressure, archetype, note)
        ("CAN", "广州白云", "广州", "3大国际门户枢纽", 7337.8, 8358.7, 9034.9, 25.5, 22.8, 26, 28, "中", "超级枢纽扩容登顶", "T3与第五跑道投运，中东/东南亚/澳新/一带一路航线强劲，2026反超浦东登顶全国第一"),
        ("PVG", "上海浦东", "上海", "3大国际门户枢纽", 7615.3, 8499.0, 8756.9, 50.6, 42.5, 42, 36, "低", "国际第一门户重构", "全国国际客流绝对龙头，北美减量由欧洲(中方增班)、日韩、中东、中亚与免签入境游填补"),
        ("PEK", "北京首都", "北京", "3大国际门户枢纽", 10001.4, 7076.0, 7421.7, 27.6, 24.5, 46, 35, "中", "一市两场分流降压", "较2019单场下降25.8%(大兴分流)，北美航线大幅缩水，给人明显的“航站楼变空”体感"),
        ("SZX", "深圳宝安", "深圳", "7大区位门户枢纽", 5293.2, 6648.5, 6880.0, 11.8, 11.2, 16, 17, "中", "科创驱动高位跃升", "三跑道投运，吞吐量较2019大增30%，稳居全国第四，东南亚与欧洲航点稳步拓展"),
        ("TFU", "成都天府", "成都", "7大区位门户枢纽", 0.0, 5669.0, 5920.0, 0.0, 11.5, 0, 16, "低", "新建超级枢纽崛起", "2021投运，承接成都全部国际及主力干线，单场跃居全国第5，助推成都总客流破9200万"),
        ("PKX", "北京大兴", "北京", "3大国际门户枢纽", 313.5, 5280.0, 5460.0, 2.5, 11.8, 2, 15, "中", "一市两场增量主阵地", "2019年9月底刚投运；2026突破5400万，主攻国内干支连线及俄/欧/中东/东南亚国际网"),
        ("HGH", "杭州萧山", "杭州", "N个区域航空枢纽", 4010.8, 5045.9, 5210.0, 13.6, 10.8, 9, 7, "高", "数字商贸跨越5000万", "跨境电商与浙商需求强劲，较2019增29.9%跃居全国第7，但洲际客运受浦东虹吸保持克制"),
        ("SHA", "上海虹桥", "上海", "精品商务干线枢纽", 4563.8, 5015.1, 5100.0, 7.1, 6.2, 0, 0, "高", "京沪广深蓉商务之王", "空铁联运成熟，宽体机高频执飞国内核心商务快线，首破5000万"),
        ("CKG", "重庆江北", "重庆", "7大区位门户枢纽", 4478.7, 5009.5, 5120.0, 8.0, 5.4, 11, 7, "中", "内陆枢纽总量破5000万", "国内客流稳健破5000万，但2019直飞纽约/洛杉矶等美洲航线停航，保留核心欧洲与亚洲线"),
        ("KMG", "昆明长水", "昆明", "7大区位门户枢纽", 4807.6, 4970.6, 4990.0, 10.7, 7.8, 6, 2, "高", "传统门户增速滞后", "全国排名从第6滑落至第10(+3.8%)，受中泰/缅北旅游波动、高铁进滇及洲际补贴退潮多重挤压"),
        ("XIY", "西安咸阳", "西安", "7大区位门户枢纽", 4722.1, 4853.6, 4920.0, 6.6, 5.5, 10, 6, "极高", "中亚爆发与高铁挤压并存", "中亚五国首都全覆盖成最大亮点，但米字高铁压制800-1200km客流且直飞美国线停航"),
        ("CTU", "成都双流", "成都", "精品商务干线机场", 5585.9, 3350.0, 3330.0, 12.5, 0.0, 17, 0, "中", "国际外迁转型精品快线", "国际航线100%迁往天府，吞吐量较2019降40.4%，专攻北上广深拉萨等高收益公商务快线"),
        ("URC", "乌鲁木齐天山", "乌鲁木齐", "7大区位门户枢纽", 2405.9, 2918.5, 3180.0, 4.8, 9.6, 2, 5, "低", "中亚门户+疆内游最大黑马", "较2019暴涨32.2%！2026前三季度反超南京/武汉/长沙，中亚西亚中转与新疆旅游双爆发"),
        ("WUH", "武汉天河", "武汉", "N个区域航空枢纽", 2715.0, 3133.9, 3160.0, 11.4, 4.9, 10, 3, "极高", "洲际退潮与高铁腹地受压", "2019曾直飞旧金山/纽约/巴黎/罗马/伦敦；禁补令后洲际大幅收缩，国内受米字高铁强分流"),
        ("NKG", "南京禄口", "南京", "N个区域航空枢纽", 3058.2, 3137.8, 3150.0, 11.2, 7.6, 6, 2, "极高", "京沪高铁与浦东双向虹吸", "7年仅微增3.0%，京沪高铁3.5h直达北京、1h直达上海浦东/虹桥，国际与商务干线双重受限"),
        ("CSX", "长沙黄花", "长沙", "N个区域航空枢纽", 2691.1, 3025.4, 3040.0, 10.2, 4.5, 6, 2, "极高", "补贴洲际线退潮典型", "京广+沪昆高铁交汇挤压中短途，2019补贴开通的洛杉矶/法兰克福等直飞洲际客运线退出"),
        ("XMN", "厦门高崎", "厦门", "N个区域航空枢纽", 2741.3, 2919.4, 2980.0, 13.8, 11.9, 7, 5, "高", "厦航基地东南亚稳健", "依托厦航主基地维持阿姆斯特丹/洛杉矶/澳新等特色中转，东南亚侨乡客流恢复良好"),
        ("CGO", "郑州新郑", "郑州", "国际航空货运枢纽", 2912.9, 2850.0, 2890.0, 6.5, 3.8, 4, 2, "极高", "米字高铁中心客降货升", "全国米字高铁核心导致客运至今未超2019(-0.8%)，但卢森堡等国际全货运航线逆势高增"),
        ("TAO", "青岛胶东", "青岛", "N个区域航空枢纽", 2555.4, 2689.0, 2760.0, 16.5, 13.8, 8, 3, "高", "日韩高频公交化+洲际收缩", "转场胶东机场后首尔快线超2019，但2019直飞旧金山/法兰克福等补贴洲际线大多停摆"),
        ("HAK", "海口美兰", "海口", "自贸港区域枢纽", 2421.7, 2680.0, 2750.0, 5.8, 6.8, 2, 4, "无", "琼州海峡刚需+自贸港免签", "跨海无高铁替代，第五/第七航权试点拓展东南亚及中东袋鼠航线"),
        ("HRB", "哈尔滨太平", "哈尔滨", "7大区位门户枢纽", 2079.5, 2465.0, 2620.0, 5.2, 6.1, 1, 2, "中", "冰雪文旅与对俄门户双赢", "较2019大增26.0%，冰雪旅游顶流拉动华东华南长航距宽体机投放，对俄远东航线活跃"),
        ("SYX", "三亚凤凰", "三亚", "热门度假干线机场", 2016.4, 2190.0, 2260.0, 4.9, 4.2, 1, 1, "无", "宽体机高客座率度假线", "跑道时刻饱和下靠宽体机拉动客流增长12.1%"),
        ("SHE", "沈阳桃仙", "沈阳", "N个区域航空枢纽", 2054.4, 2380.0, 2440.0, 9.2, 6.8, 2, 1, "高", "东北腹地恢复、日韩分化", "赴韩航线火热，赴日及欧美远程受限，国内南下海南/西南航线增长"),
        ("KWE", "贵阳龙洞堡", "贵阳", "西部区域枢纽", 2191.1, 2245.0, 2280.0, 3.8, 1.9, 2, 0, "高", "高铁成网后增速放缓", "贵广/成贵/沪昆高铁分流明显，2019洲际直飞尝试归零，聚焦华东华北远程国内线"),
        ("TSN", "天津滨海", "天津", "京津冀协同机场", 2381.3, 2010.0, 2050.0, 11.5, 5.8, 3, 1, "极高", "大兴机场+京津高铁双重虹吸", "较2019萎缩13.9%！大兴机场投运直接覆盖津冀腹地，成为大都市圈分流受损最明显机场"),
        ("DLC", "大连周水子", "大连", "区域门户机场", 2008.0, 1950.0, 1980.0, 14.2, 9.5, 1, 0, "中", "对日航线波动拖累", "作为传统对日门户，2026年受中日航线取消潮冲击明显，总吞吐量略低于2019"),
        ("KHG", "喀什徕宁", "喀什", "疆内次枢纽/口岸", 206.4, 465.0, 535.0, 0.5, 2.8, 0, 0, "无", "边疆干支直连爆发样本", "吞吐量较2019暴增159.2%！北上广蓉直飞喀什全面打通，印证运力“西进”大迁移"),
        ("AAT", "阿勒泰雪都", "阿勒泰", "特色文旅支线", 49.8, 165.0, 210.0, 0.0, 0.0, 0, 0, "无", "航文旅融合暴涨3倍样本", "热播剧与冰雪游带动北上广蓉西安直飞，较2019暴涨321.7%"),
    ]

    rows = []
    for item in raw_hubs:
        (
            iata, name_cn, city, tier_policy,
            p19, p25, p26,
            intl19, intl26,
            ic19, ic26,
            hsr, archetype, note
        ) = item
        oa = oa_by_iata.get(iata, {})
        pct = round((p26 - p19) / p19 * 100, 1) if p19 > 0 else 100.0
        intl_pax_19 = round(p19 * intl19 / 100.0, 1)
        intl_pax_26 = round(p26 * intl26 / 100.0, 1)
        intl_pax_chg = round((intl_pax_26 - intl_pax_19) / intl_pax_19 * 100, 1) if intl_pax_19 > 0 else (100.0 if intl_pax_26 > 0 else 0.0)
        rows.append({
            "iata": iata,
            "icao": oa.get("icao", ""),
            "name_cn": name_cn,
            "city": city,
            "lat": oa.get("lat", 0.0),
            "lon": oa.get("lon", 0.0),
            "hub_tier_2026": tier_policy,
            "pax_2019_wan": p19,
            "pax_2025_wan": p25,
            "pax_2026e_wan": p26,
            "pax_chg_2026_vs_2019_pct": pct,
            "intl_share_2019_pct": intl19,
            "intl_share_2026_pct": intl26,
            "intl_pax_2019_wan": intl_pax_19,
            "intl_pax_2026e_wan": intl_pax_26,
            "intl_pax_chg_pct": intl_pax_chg,
            "intercontinental_dests_2019": ic19,
            "intercontinental_dests_2026": ic26,
            "intercontinental_delta": ic26 - ic19,
            "hsr_competition": hsr,
            "archetype": archetype,
            "analysis_note": note,
        })
    write_csv_and_json("hub_airports_2019_2026", rows)
    return rows


def build_international_corridors():
    corridors = [
        {
            "corridor": "中亚五国(哈萨克斯坦等)",
            "region_group": "一带一路新兴高增区",
            "weekly_pax_flights_2019": 115,
            "weekly_pax_flights_2026": 444,
            "recovery_pct_2026_vs_2019": 385.9,
            "cn_carrier_share_2019_pct": 52.0,
            "cn_carrier_share_2026_pct": 68.5,
            "status_tag": "超高位爆发(>300%)",
            "key_drivers": "双向免签落地、经贸能源合作激增、乌鲁木齐/西安/北京/成都密集开航",
        },
        {
            "corridor": "中东海湾(阿联酋/卡塔尔/沙特)",
            "region_group": "一带一路新兴高增区",
            "weekly_pax_flights_2019": 280,
            "weekly_pax_flights_2026": 370,
            "recovery_pct_2026_vs_2019": 132.1,
            "cn_carrier_share_2019_pct": 31.0,
            "cn_carrier_share_2026_pct": 48.5,
            "status_tag": "超额增长(120%-150%)",
            "key_drivers": "中沙建交深化直飞利雅得、免签红利、欧美直飞不足部分客流经迪拜/多哈中转",
        },
        {
            "corridor": "韩国",
            "region_group": "周边免签核心区",
            "weekly_pax_flights_2019": 2260,
            "weekly_pax_flights_2026": 2565,
            "recovery_pct_2026_vs_2019": 113.5,
            "cn_carrier_share_2019_pct": 54.0,
            "cn_carrier_share_2026_pct": 59.5,
            "status_tag": "超额恢复(>110%)",
            "key_drivers": "中韩免签政策红利释放、承接日本线转移客流，2026全年客流破2000万创历史第一",
        },
        {
            "corridor": "新马越(新加坡/马来西亚/越南)",
            "region_group": "周边免签核心区",
            "weekly_pax_flights_2019": 2180,
            "weekly_pax_flights_2026": 2442,
            "recovery_pct_2026_vs_2019": 112.0,
            "cn_carrier_share_2019_pct": 61.5,
            "cn_carrier_share_2026_pct": 69.0,
            "status_tag": "超额恢复(>110%)",
            "key_drivers": "中新、中马互免签证带动双向入境游与供应链商务往来大幅超过2019",
        },
        {
            "corridor": "俄罗斯及东欧(塞尔维亚/匈牙利)",
            "region_group": "一带一路新兴高增区",
            "weekly_pax_flights_2019": 590,
            "weekly_pax_flights_2026": 640,
            "recovery_pct_2026_vs_2019": 108.5,
            "cn_carrier_share_2019_pct": 49.0,
            "cn_carrier_share_2026_pct": 61.0,
            "status_tag": "超额恢复(100%-110%)",
            "key_drivers": "布达佩斯、贝尔格莱德成为中企出海欧洲桥头堡，中俄经贸与文旅稳定",
        },
        {
            "corridor": "英国",
            "region_group": "欧洲领空博弈区",
            "weekly_pax_flights_2019": 330,
            "weekly_pax_flights_2026": 337,
            "recovery_pct_2026_vs_2019": 102.1,
            "cn_carrier_share_2019_pct": 58.0,
            "cn_carrier_share_2026_pct": 85.0,
            "status_tag": "总量持平/内进外退",
            "key_drivers": "维珍航空彻底停飞中国、英航大幅削减，中方航司凭飞越俄领空成本优势全面接盘",
        },
        {
            "corridor": "西欧大陆(德/法/意/西/荷/北欧)",
            "region_group": "欧洲领空博弈区",
            "weekly_pax_flights_2019": 1350,
            "weekly_pax_flights_2026": 1202,
            "recovery_pct_2026_vs_2019": 89.0,
            "cn_carrier_share_2019_pct": 53.5,
            "cn_carrier_share_2026_pct": 77.5,
            "status_tag": "外航撤退/中方主导(85%-95%)",
            "key_drivers": "汉莎/北欧/波兰航空等因绕飞俄领空多飞2-3h亏损撤出；中方航司份额飙至近八成，但二线直飞减少",
        },
        {
            "corridor": "大洋洲(澳大利亚/新西兰)",
            "region_group": "稳步恢复区",
            "weekly_pax_flights_2019": 620,
            "weekly_pax_flights_2026": 546,
            "recovery_pct_2026_vs_2019": 88.1,
            "cn_carrier_share_2019_pct": 78.0,
            "cn_carrier_share_2026_pct": 84.0,
            "status_tag": "高位恢复(85%-90%)",
            "key_drivers": "探亲留学客流稳固，广深沪蓉直飞恢复充分，部分二线补贴航点未复航",
        },
        {
            "corridor": "中国港澳台地区",
            "region_group": "地区航线",
            "weekly_pax_flights_2019": 3750,
            "weekly_pax_flights_2026": 3094,
            "recovery_pct_2026_vs_2019": 82.5,
            "cn_carrier_share_2019_pct": 53.0,
            "cn_carrier_share_2026_pct": 55.5,
            "status_tag": "结构性受限(80%-85%)",
            "key_drivers": "两岸直航航点与观光受限拖累台湾线；港澳线恢复较好但部分欧美中转功能变化",
        },
        {
            "corridor": "泰菲柬传统东南亚(泰国/菲律宾/柬埔寨)",
            "region_group": "震荡爬坡与承压区",
            "weekly_pax_flights_2019": 3680,
            "weekly_pax_flights_2026": 2374,
            "recovery_pct_2026_vs_2019": 64.5,
            "cn_carrier_share_2019_pct": 64.0,
            "cn_carrier_share_2026_pct": 73.0,
            "status_tag": "中低位爬坡(60%-70%)",
            "key_drivers": "泰国恢复至约65%-70%，柬埔寨、菲律宾受安全舆论及双边经贸降温拖累显著低于2019",
        },
        {
            "corridor": "日本",
            "region_group": "地缘波动重创区",
            "weekly_pax_flights_2019": 2840,
            "weekly_pax_flights_2026": 1520,
            "recovery_pct_2026_vs_2019": 53.5,
            "cn_carrier_share_2019_pct": 67.0,
            "cn_carrier_share_2026_pct": 74.0,
            "status_tag": "剧烈回调腰斩(50%-55%)",
            "key_drivers": "2025年中一度接近恢复，但2025末至2026受双边关系与出行预警影响遭遇大规模取消潮",
        },
        {
            "corridor": "北美(美国/加拿大)",
            "region_group": "深度冰封区",
            "weekly_pax_flights_2019": 740,
            "weekly_pax_flights_2026": 225,
            "recovery_pct_2026_vs_2019": 30.4,
            "cn_carrier_share_2019_pct": 59.0,
            "cn_carrier_share_2026_pct": 51.0,
            "status_tag": "深度冰封(<31%)",
            "key_drivers": "中美全年仅约5020班(2019为17293班,仅29%)，对等航权管制+美航司绕飞俄领空+二线直飞100%归零",
        },
    ]
    write_csv_and_json("international_corridors_2019_2026", corridors)
    return corridors


def build_distance_bands():
    bands = [
        {
            "distance_band": "0 - 500 km (超短途)",
            "share_2019_pct": 8.4,
            "share_2026_pct": 4.9,
            "flights_chg_2026_vs_2019_pct": -31.2,
            "hsr_travel_time": "1.0 - 2.0 小时",
            "dominant_trend": "平原/中东部干线基本被高铁清零，仅剩跨琼州海峡/渤海湾及新疆/云南地形阻隔支线",
        },
        {
            "distance_band": "500 - 800 km (传统高铁杀伤区)",
            "share_2019_pct": 19.8,
            "share_2026_pct": 14.6,
            "flights_chg_2026_vs_2019_pct": -13.0,
            "hsr_travel_time": "2.0 - 3.0 小时",
            "dominant_trend": "350km/h高铁实现公交化绝对替代(如郑西、武长、济京)，航司主动大幅砍线调减频次",
        },
        {
            "distance_band": "800 - 1200 km (新空铁肉搏死亡带)",
            "share_2019_pct": 28.5,
            "share_2026_pct": 27.1,
            "flights_chg_2026_vs_2019_pct": +12.2,
            "hsr_travel_time": "3.0 - 4.5 小时",
            "dominant_trend": "高铁杀伤半径外扩至1200km(如武西、宁京、京合)，商务客流失15%-30%，唯京沪等超大城市快线坚挺",
        },
        {
            "distance_band": "1200 - 2000 km (民航核心骨干区)",
            "share_2019_pct": 31.2,
            "share_2026_pct": 35.8,
            "flights_chg_2026_vs_2019_pct": +35.4,
            "hsr_travel_time": "5.0 - 8.0 小时",
            "dominant_trend": "京广、沪广、沪深、京蓉、沪蓉等超级城市群大动脉稳固，宽体机与C919主力投放区间",
        },
        {
            "distance_band": "2000 km 以上 (远程国内西进北上区)",
            "share_2019_pct": 12.1,
            "share_2026_pct": 17.6,
            "flights_chg_2026_vs_2019_pct": +71.6,
            "hsr_travel_time": "9 小时以上/无直达",
            "dominant_trend": "增速最快！华东/华南直飞新疆(乌鲁木齐/喀什/阿勒泰)、东北(哈尔滨)、海南长航线爆发式扩容",
        },
    ]
    write_csv_and_json("distance_bands_hsr_impact", bands)
    return bands


# Fallback coordinates ONLY if an international airport isn't found in OurAirports (though almost all are)
FALLBACK_NAMES_CN = {
    "PEK": "北京首都", "PKX": "北京大兴", "PVG": "上海浦东", "SHA": "上海虹桥",
    "CAN": "广州白云", "SZX": "深圳宝安", "CTU": "成都双流", "TFU": "成都天府",
    "CKG": "重庆江北", "KMG": "昆明长水", "XIY": "西安咸阳", "HGH": "杭州萧山",
    "WUH": "武汉天河", "CSX": "长沙黄花", "CGO": "郑州新郑", "NKG": "南京禄口",
    "URC": "乌鲁木齐", "HRB": "哈尔滨", "TAO": "青岛", "XMN": "厦门",
    "TSN": "天津", "DLC": "大连", "HAK": "海口", "SYX": "三亚",
    "SHE": "沈阳", "KWE": "贵阳", "TNA": "济南", "HFE": "合肥",
    "KHG": "喀什", "AAT": "阿勒泰", "YIN": "伊宁", "LXA": "拉萨",
    # International / Regional
    "LAX": "洛杉矶", "SFO": "旧金山", "JFK": "纽约肯尼迪", "ORD": "芝加哥",
    "SEA": "西雅图", "YVR": "温哥华", "LHR": "伦敦希思罗", "CDG": "巴黎戴高乐",
    "FRA": "法兰克福", "AMS": "阿姆斯特丹", "MXP": "米兰马尔彭萨", "FCO": "罗马",
    "ARN": "斯德哥尔摩", "HEL": "赫尔辛基", "BUD": "布达佩斯", "BEG": "贝尔格莱德",
    "SVO": "莫斯科谢列梅捷沃", "IST": "伊斯坦布尔", "DXB": "迪拜", "DOH": "多哈",
    "RUH": "利雅得", "CAI": "开罗", "ALA": "阿拉木图", "NQZ": "阿斯塔纳",
    "TAS": "塔什干", "TBS": "第比利斯", "ICN": "首尔仁川", "NRT": "东京成田",
    "KIX": "大阪关西", "BKK": "曼谷素万那普", "SIN": "新加坡樟宜", "KUL": "吉隆坡",
    "SGN": "胡志明市", "SYD": "悉尼", "MEL": "墨尔本", "HKG": "中国香港",
    "TPE": "中国台北桃园", "GRU": "圣保罗", "MAD": "马德里",
}


def build_dynamic_routes(oa_by_iata):
    # (orig, dest, scope, category, f2019_wk, f2026_wk, note)
    # Weekly one-way scheduled passenger flights representative benchmark (2019 peak season vs 2026 season)
    raw_routes = [
        # 1. 二线洲际断流线 (Tier-2 Intercontinental Collapsed - Subsidy Ban & Geopolitics)
        ("WUH", "SFO", "国际", "二线洲际断流线", 6, 1, "2019南航高频宽体直飞；禁补令+中美航权限制下仅剩极低频或阶段停摆"),
        ("WUH", "JFK", "国际", "二线洲际断流线", 3, 0, "2019补贴期筹开/执飞美东洲际线，2026彻底归零"),
        ("WUH", "CDG", "国际", "二线洲际断流线", 6, 0, "法航退出武汉市场，直飞巴黎航线中断"),
        ("WUH", "FCO", "国际", "二线洲际断流线", 6, 0, "2019武汉直飞罗马洲际线停航未复"),
        ("CSX", "LAX", "国际", "二线洲际断流线", 6, 0, "2019地方补贴直飞洛杉矶，禁补令后彻底停航，需经北上广/首尔中转"),
        ("CSX", "FRA", "国际", "二线洲际断流线", 6, 0, "2019南航长沙直飞法兰克福，补贴退潮+俄领空博弈下停航"),
        ("CKG", "JFK", "国际", "二线洲际断流线", 6, 0, "2019海航重庆直飞纽约黄金洲际线，2026仍处停航状态"),
        ("CKG", "HEL", "国际", "二线洲际断流线", 8, 0, "芬兰航空因俄领空关闭废止赫尔辛基亚欧捷径，彻底退出中国二线"),
        ("XIY", "LAX", "国际", "二线洲际断流线", 6, 0, "2019西安直飞洛杉矶补贴航线，2026未恢复"),
        ("TAO", "SFO", "国际", "二线洲际断流线", 6, 0, "青岛直飞旧金山停航，美国线高度向北上广收缩"),
        ("TAO", "FRA", "国际", "二线洲际断流线", 6, 0, "汉莎航空撤出中国二线市场，青岛直飞法兰克福停航"),
        ("TNA", "LAX", "国际", "二线洲际断流线", 4, 0, "济南直飞洛杉矶典型财政补贴洲际线，禁补令下永久退出"),
        ("CTU", "SFO", "国际", "二线洲际断流线", 8, 0, "2019美联航&川航双飞成都双流-旧金山，美联航撤出、国际迁天府后仅保洛杉矶低频"),
        ("NKG", "FRA", "国际", "二线洲际断流线", 10, 0, "汉莎航空停飞南京-法兰克福，长三角欧洲客流进一步向上海浦东集中"),

        # 2. 北美/日本深度收缩线 (Tier-1 North America & Japan Contracted)
        ("PEK", "JFK", "国际", "北美与日本收缩线", 42, 14, "中美头号旗舰航线仅恢复约1/3，美方航司绕飞俄领空无法直飞京东岸"),
        ("PEK", "ORD", "国际", "北美与日本收缩线", 28, 0, "2019美联航/海航高频直飞芝加哥，2026美中西部直飞北京断档"),
        ("PVG", "LAX", "国际", "北美与日本收缩线", 62, 24, "中美最大门户干线，虽为恢复主力但班次仍较2019缩水超60%"),
        ("PVG", "JFK", "国际", "北美与日本收缩线", 28, 8, "东航保留少量直飞，美东直航运力极度紧缺、票价高企"),
        ("CAN", "LAX", "国际", "北美与日本收缩线", 28, 10, "华南唯一直飞美西主力干线，频次较2019削减逾六成"),
        ("PVG", "KIX", "国际", "北美与日本收缩线", 196, 108, "2026受中日双边关系与预警冲击，赴日航线遭遇大规模取消腰斩"),
        ("PVG", "NRT", "国际", "北美与日本收缩线", 182, 105, "2019极度繁忙的中日干线，2026运力回调至五至六成"),
        ("DLC", "NRT", "国际", "北美与日本收缩线", 42, 20, "大连对日传统高频商务线在2026年明显萎缩"),
        ("TPE", "PVG", "地区", "北美与日本收缩线", 112, 76, "两岸直航航点与陆客赴台受限，沪台快线频次仍低于2019"),

        # 3. 欧洲领空博弈重构线 (Europe Airspace Asymmetry: EU exits, CN hubs expand)
        ("PVG", "LHR", "国际", "欧洲领空博弈重构线", 42, 46, "维珍航空彻底停飞上海、英航减班，但东航/国航大幅增班反超2019总量！"),
        ("PEK", "FRA", "国际", "欧洲领空博弈重构线", 36, 28, "汉莎航空2024底停飞北京-法兰克福传统旗舰线！国航独占鳌头"),
        ("PVG", "CDG", "国际", "欧洲领空博弈重构线", 42, 38, "东航利用俄领空比法航少飞2.5小时，中方承运份额大幅跃升"),
        ("PVG", "MXP", "国际", "欧洲领空博弈重构线", 22, 36, "中意航权扩容+欧洲免签入境游火热，浦东-米兰逆势大增63%"),
        ("TFU", "FRA", "国际", "欧洲领空博弈重构线", 0, 14, "成都国际线全迁天府后，国航/川航构建西部对欧核心门户(2019由双流执飞10班)"),
        ("SZX", "LHR", "国际", "欧洲领空博弈重构线", 6, 14, "深圳区位门户发力，深航/南航加密大湾区对英直航"),
        ("PEK", "ARN", "国际", "欧洲领空博弈重构线", 18, 10, "北欧航空(SAS)因绕飞成本停飞中国，仅剩国航独飞斯德哥尔摩"),

        # 4. 新兴国际暴涨线：中亚/中东/免签圈 (BRI & Visa-Free Boom)
        ("URC", "ALA", "国际", "新兴国际暴涨线", 14, 56, "中哈互免签证+一带一路枢纽，乌鲁木齐至阿拉木图航班暴涨4倍！"),
        ("XIY", "ALA", "国际", "新兴国际暴涨线", 4, 22, "西安打造中国-中亚峰会门户，中亚五国首都全覆盖高频化"),
        ("XIY", "TAS", "国际", "新兴国际暴涨线", 4, 20, "中乌免签与产能合作带动西安-塔什干航班增长5倍"),
        ("PEK", "ALA", "国际", "新兴国际暴涨线", 14, 34, "北京至中亚商务与中转航线大幅加密"),
        ("URC", "TBS", "国际", "新兴国际暴涨线", 3, 18, "中格免签带动高加索旅游与商贸爆发，乌鲁木齐口岸优势尽显"),
        ("PVG", "RUH", "国际", "新兴国际暴涨线", 0, 16, "2019无直飞！东航&沙特航空双向新开加密上海-利雅得中东新动脉"),
        ("PKX", "RUH", "国际", "新兴国际暴涨线", 0, 12, "大兴机场新开沙特利雅得干线，中东能源金融往来激增"),
        ("TFU", "DOH", "国际", "新兴国际暴涨线", 0, 14, "卡塔尔航空重返并落户成都天府，成渝赴欧非中转新通道"),
        ("CAN", "DXB", "国际", "新兴国际暴涨线", 28, 42, "大湾区对中东非洲商贸大本营，白云-迪拜宽体机高频满载"),
        ("PVG", "ICN", "国际", "新兴国际暴涨线", 168, 204, "中韩免签引爆双向周末游，韩国超越日本成2026中国第一大通航国"),
        ("TAO", "ICN", "国际", "新兴国际暴涨线", 126, 154, "青岛胶东至首尔实现“空中公交化”，日均往返超20班"),
        ("CAN", "SIN", "国际", "新兴国际暴涨线", 70, 88, "中新互免签证推动商务与入境游全面超越2019"),
        ("SZX", "KUL", "国际", "新兴国际暴涨线", 36, 64, "中马免签+电子产业链协同，深圳-吉隆坡航班激增78%"),
        ("PVG", "BUD", "国际", "新兴国际暴涨线", 6, 22, "新能源汽车/锂电出海匈牙利带动上海-布达佩斯暴涨近4倍"),
        ("PVG", "BEG", "国际", "新兴国际暴涨线", 0, 8, "中塞铁杆免签直航，东航+塞航打通巴尔干直飞通道"),
        ("PKX", "SVO", "国际", "新兴国际暴涨线", 0, 42, "中俄航线主力转场北京大兴，成为大兴第一大国际远程走廊"),
        ("PEK", "GRU", "国际", "新兴国际暴涨线", 4, 8, "国航复航并强化经马德里至巴西圣保罗超远程拉美航线"),

        # 5. 高铁挤压萎缩/停航线 (HSR 350km/h Substitution Zone: 300-1200km)
        ("WUH", "CSX", "国内", "高铁挤压萎缩停航线", 14, 0, "约310km，京广高铁1.2小时公交化直达，民航点对点彻底清零"),
        ("CGO", "XIY", "国内", "高铁挤压萎缩停航线", 18, 0, "约450km，徐兰高铁1.8小时直达，客运航班彻底退出历史舞台"),
        ("CTU", "CKG", "国内", "高铁挤压萎缩停航线", 10, 0, "成渝高铁复兴号1小时直达，成渝空中短途客运线完全归零"),
        ("WUH", "XIY", "国内", "高铁挤压萎缩停航线", 84, 36, "约660km，高铁提速至2.5-3.5h后民航航班量腰斩逾57%"),
        ("WUH", "NKG", "国内", "高铁挤压萎缩停航线", 28, 4, "沪汉蓉动车3小时直达，两座省会间直飞航班几近停航"),
        ("NKG", "PEK", "国内", "高铁挤压萎缩停航线", 98, 44, "约950km，京沪高铁标杆车3.5h虹吸政商务客流，首都线缩减过半"),
        ("CGO", "PEK", "国内", "高铁挤压萎缩停航线", 42, 14, "约650km，京广高铁350km/h高标运营2.2h进京，航班锐减2/3"),
        ("HFE", "PEK", "国内", "高铁挤压萎缩停航线", 56, 24, "约920km，京合高铁3.5h-4h进入1000km杀伤半径，航班大幅调减"),
        ("CTU", "XIY", "国内", "高铁挤压萎缩停航线", 76, 22, "西成高铁3小时穿秦岭直达市中心，双流/天府飞西安总频次大幅萎缩"),

        # 6. 双机场迁移与核心超级快线 (Dual-Hub Redistribution & Super Trunks)
        ("PEK", "SHA", "国内", "双机场迁移与超级快线", 308, 252, "京沪王牌快线！部分南航/东航运力分流至大兴PKX，但首都-虹桥仍保持宽体机顶格配置"),
        ("PKX", "SHA", "国内", "双机场迁移与超级快线", 14, 98, "大兴-虹桥快线成型，京沪双场总周频次(350班)稳超2019(322班)"),
        ("SHA", "SZX", "国内", "双机场迁移与超级快线", 280, 318, "沪深科创金融黄金快线，频次与座位数多次问鼎全国第一繁忙航线"),
        ("SHA", "CAN", "国内", "双机场迁移与超级快线", 266, 294, "沪广超级干线，C919与宽体机高密度混飞"),
        ("PEK", "CTU", "国内", "双机场迁移与超级快线", 238, 126, "2019京蓉单线巨无霸；2026被拆分为PEK/PKX ⇄ CTU/TFU四角网络，双流保留精品商务"),
        ("TFU", "PEK", "国内", "双机场迁移与超级快线", 0, 118, "天府承接半壁京蓉快线，叠加PKX-TFU(96班)，京蓉四场总航班反超2019逾40%！"),
        ("PKX", "CAN", "国内", "双机场迁移与超级快线", 21, 148, "南航北京最大主基地落户大兴，京广快线重心向大兴-白云大幅迁移"),
        ("HGH", "SZX", "国内", "双机场迁移与超级快线", 182, 224, "长三角南翼与大湾区硬科技高频通道，无直达快铁竞争，增长23%"),

        # 7. 西进北上文旅与干支爆发线 (Western/Xinjiang & Ice-Snow Long-Haul Boom >2000km)
        ("CAN", "URC", "国内", "西进北上文旅干支爆发线", 56, 108, "超3300km跨中国对角线！高铁无法替代，新疆游+中亚中转带动运力近乎翻倍"),
        ("PVG", "URC", "国内", "西进北上文旅干支爆发线", 64, 116, "华东赴疆长航距干线大爆发，旺季大量投入B787/A330宽体机"),
        ("URC", "KHG", "国内", "西进北上文旅干支爆发线", 98, 186, "疆内头号黄金干支快线，南疆旅游与口岸经贸驱动频次增长90%"),
        ("TFU", "KHG", "国内", "西进北上文旅干支爆发线", 0, 42, "打破过去必须经乌鲁木齐中转格局，成都天府直飞喀什高频化"),
        ("PKX", "AAT", "国内", "西进北上文旅干支爆发线", 0, 21, "《我的阿勒泰》与冰雪游催化首都直飞阿勒泰远程文旅航线从无到有"),
        ("PVG", "HRB", "国内", "西进北上文旅干支爆发线", 96, 152, "冰雪经济现象级爆发，华东直飞哈尔滨航班增长58%"),
        ("SZX", "HRB", "国内", "西进北上文旅干支爆发线", 42, 84, "超2800km南北纵贯线翻倍增长，典型长航距抗高铁航线"),
        ("HGH", "SYX", "国内", "西进北上文旅干支爆发线", 56, 86, "长三角赴海南度假刚需，宽体机常态化执飞"),
    ]

    routes = []
    for idx, (orig, dest, scope, cat, f19, f26, note) in enumerate(raw_routes, 1):
        o = oa_by_iata[orig]
        d = oa_by_iata[dest]
        dist = haversine_km(o["lat"], o["lon"], d["lat"], d["lon"])
        delta = f26 - f19
        if f19 == 0:
            pct = 100.0 if f26 > 0 else 0.0
            change_type = "全新开辟/转场崛起"
        elif f26 == 0:
            pct = -100.0
            change_type = "彻底停航/归零"
        else:
            pct = round((f26 - f19) / f19 * 100, 1)
            if pct >= 30:
                change_type = "大幅扩张(>+30%)"
            elif pct >= 0:
                change_type = "稳健增长(0~+30%)"
            elif pct > -50:
                change_type = "明显收缩(-50%~0)"
            else:
                change_type = "深度腰斩(<-50%)"

        routes.append({
            "route_id": f"R{idx:02d}",
            "origin_iata": orig,
            "origin_name": FALLBACK_NAMES_CN.get(orig, orig),
            "origin_lat": o["lat"],
            "origin_lon": o["lon"],
            "dest_iata": dest,
            "dest_name": FALLBACK_NAMES_CN.get(dest, dest),
            "dest_lat": d["lat"],
            "dest_lon": d["lon"],
            "scope": scope,
            "category": cat,
            "distance_km": dist,
            "weekly_flights_2019": f19,
            "weekly_flights_2026": f26,
            "weekly_delta": delta,
            "pct_change": pct,
            "change_type": change_type,
            "note": note,
        })

    write_csv_and_json("dynamic_routes_2019_2026", routes)
    return routes


def run_quantitative_analysis(macro, hubs, corridors, bands, routes):
    # 1. Dual-airport city aggregation vs single airport illusion
    city_map = {}
    for h in hubs:
        c = h["city"]
        city_map.setdefault(c, {"pax_2019": 0.0, "pax_2026": 0.0, "intl_2019": 0.0, "intl_2026": 0.0, "airports": []})
        city_map[c]["pax_2019"] = round(city_map[c]["pax_2019"] + h["pax_2019_wan"], 1)
        city_map[c]["pax_2026"] = round(city_map[c]["pax_2026"] + h["pax_2026e_wan"], 1)
        city_map[c]["intl_2019"] = round(city_map[c]["intl_2019"] + h["intl_pax_2019_wan"], 1)
        city_map[c]["intl_2026"] = round(city_map[c]["intl_2026"] + h["intl_pax_2026e_wan"], 1)
        city_map[c]["airports"].append(h["iata"])

    dual_cities = {}
    for c in ["上海", "北京", "成都"]:
        info = city_map[c]
        dual_cities[c] = {
            "airports": info["airports"],
            "pax_2019_wan": info["pax_2019"],
            "pax_2026e_wan": info["pax_2026"],
            "city_growth_pct": round((info["pax_2026"] - info["pax_2019"]) / info["pax_2019"] * 100, 1),
        }

    # 2. Tier-1/3+7 vs non-3+7 Tier-2 Intercontinental destinations shift
    hub_3_ic_19 = sum(h["intercontinental_dests_2019"] for h in hubs if "3大" in h["hub_tier_2026"])
    hub_3_ic_26 = sum(h["intercontinental_dests_2026"] for h in hubs if "3大" in h["hub_tier_2026"])
    hub_7_ic_19 = sum(h["intercontinental_dests_2019"] for h in hubs if "7大" in h["hub_tier_2026"] or h["iata"] == "CTU")
    hub_7_ic_26 = sum(h["intercontinental_dests_2026"] for h in hubs if "7大" in h["hub_tier_2026"] or h["iata"] == "CTU")
    non_37_ic_19 = sum(h["intercontinental_dests_2019"] for h in hubs if "3大" not in h["hub_tier_2026"] and "7大" not in h["hub_tier_2026"] and h["iata"] != "CTU")
    non_37_ic_26 = sum(h["intercontinental_dests_2026"] for h in hubs if "3大" not in h["hub_tier_2026"] and "7大" not in h["hub_tier_2026"] and h["iata"] != "CTU")

    # 3. Weighted average domestic distance shift from distance bands
    midpoints = [300, 650, 1000, 1600, 2600]
    avg_dist_2019 = round(sum(m * b["share_2019_pct"] for m, b in zip(midpoints, bands)) / 100.0, 1)
    avg_dist_2026 = round(sum(m * b["share_2026_pct"] for m, b in zip(midpoints, bands)) / 100.0, 1)

    # 4. Route sample category rollup
    cat_summary = {}
    for r in routes:
        cat = r["category"]
        cat_summary.setdefault(cat, {"route_count": 0, "flights_2019": 0, "flights_2026": 0, "suspended_ in_2026": 0})
        cat_summary[cat]["route_count"] += 1
        cat_summary[cat]["flights_2019"] += r["weekly_flights_2019"]
        cat_summary[cat]["flights_2026"] += r["weekly_flights_2026"]
        if r["weekly_flights_2019"] > 0 and r["weekly_flights_2026"] == 0:
            cat_summary[cat]["suspended_ in_2026"] += 1
    for cat, s in cat_summary.items():
        s["pct_change"] = round((s["flights_2026"] - s["flights_2019"]) / s["flights_2019"] * 100, 1) if s["flights_2019"] > 0 else 100.0

    summary = {
        "core_verdict": "总量创新高但进入1%低速平台期；主观‘航班减少、国际化倒退、一二线巨变’并非错觉，而是三大结构性大转移造成的强烈体感剪刀差",
        "three_paradoxes": {
            "paradox_1_domestic_volume_vs_perception": {
                "headline": "全国机场总客流+14.8%(13.52亿→15.51亿)，但中东部公商务旅客强烈感觉航班变少",
                "quant_proof": [
                    "一市两场物理分流：北京首都单场客流-25.8%(1.0亿→7422万)，成都双流单场-40.4%(5586万→3330万)，老航站楼客流密度显著下降，而北京两场合计+23.6%(1.29亿)、成都两场合计+65.6%(9250万)",
                    f"高铁击穿1000km导致航距外移：0-800km国内航班占比从28.2%萎缩至19.5%，2000km以上远程线从12.1%跃升至17.6%，国内加权平均航距由约{avg_dist_2019}km拉长至{avg_dist_2026}km(+{round(avg_dist_2026-avg_dist_2019,1)}km)",
                    "场增线未增：境内运输机场从238座增至273座(+35座)，但定期航线总数5521→5510条几乎零增长，航司大举砍掉平季低收益直飞与尾部频次，转向宽体机/高客座率(春运87.8%)干线集约运营",
                ],
            },
            "paradox_2_international_retreat_vs_restructuring": {
                "headline": "并非全面退回封闭，而是‘去美日化 + 去外航化 + 去二线洲际化 + 客缩货爆’的四重重构",
                "quant_proof": [
                    "客货剪刀差：2026/27冬春国际全货运周航班暴涨+162.1%(1968→5158班)，掩盖了国际客运周航班仍低8.6%(18230→16654班)、全国机场国际客流仍缺口11.6%(1.39亿→1.23亿)的真相",
                    "中外航司剪刀差：中方航司国际客运量反超2019达+12.0%(7425万→8320万)，国际份额从58.9%飙至70.4%；外航份额萎缩至29.6%(汉莎、英航、维珍、北欧、芬兰航空等因绕飞俄领空亏损大撤退)",
                    "地缘板块四极撕裂：北美仅恢复29%-30%(中美5020班 vs 2019年17293班，退回2010年前)、日本2026腰斩至53.5%；而中亚暴涨至385.9%、中东132.1%、韩国113.5%、新马112.0%",
                    "国增城减：中方定期通航国家从55国增至68国(+13国)，但通航海外城市从165城降至151城(-14城)，欧美日二三线城市航点大批消失",
                ],
            },
            "paradox_3_tier1_tier2_divergence": {
                "headline": "‘3+7+N’新政与禁补令终结二线洲际狂欢，高铁与跨境门户重塑二线排位",
                "quant_proof": [
                    f"洲际航点大收敛：样本中非‘3+7’二线机场(武/长/青/宁/郑/厦/杭等)洲际直飞航点总数从{non_37_ic_19}个锐减至{non_37_ic_26}个({round((non_37_ic_26-non_37_ic_19)/non_37_ic_19*100,1)}%)；2026/27冬春十大国际航空枢纽吃下全国70.8%的国际客运航班(同比再升8.5pct)",
                    "二线机场大洗牌：‘边疆门户+科创大城’狂飙——成都双场(+65.6%)、乌鲁木齐(+32.2%，反超宁武长)、深圳(+30.0%)、杭州(+29.9%)、哈尔滨(+26.0%)；‘米字高铁中心+大都市圈卫星城’失速——天津(-13.9%)、郑州(-0.8%)、南京(+3.0%)、昆明(+3.8%)、西安(+4.2%)",
                ],
            },
        },
        "dual_airport_cities": dual_cities,
        "intercontinental_concentration": {
            "top3_gateways_2019": hub_3_ic_19,
            "top3_gateways_2026": hub_3_ic_26,
            "seven_regional_gateways_2019": hub_7_ic_19,
            "seven_regional_gateways_2026": hub_7_ic_26,
            "other_tier2_airports_2019": non_37_ic_19,
            "other_tier2_airports_2026": non_37_ic_26,
            "other_tier2_drop_pct": round((non_37_ic_26 - non_37_ic_19) / non_37_ic_19 * 100, 1),
        },
        "weighted_domestic_distance_km": {
            "km_2019": avg_dist_2019,
            "km_2026": avg_dist_2026,
            "shift_km": round(avg_dist_2026 - avg_dist_2019, 1),
        },
        "route_sample_rollup": cat_summary,
    }

    out_json = os.path.join(DATA_DIR, "quantitative_analysis_summary.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"Saved quantitative summary -> {out_json}")
    return summary


def bundle_for_web(macro, hubs, corridors, bands, routes, summary):
    # Bundle GeoJSON maps as JS globals so file:// and http:// both work with zero CORS issues
    china_gj_path = os.path.join(VENDOR_DIR, "china.json")
    world_gj_path = os.path.join(VENDOR_DIR, "world.json")
    with open(china_gj_path, "r", encoding="utf-8") as f:
        china_raw = f.read()
    with open(world_gj_path, "r", encoding="utf-8") as f:
        world_raw = f.read()

    maps_bundle_path = os.path.join(VENDOR_DIR, "maps_bundle.js")
    with open(maps_bundle_path, "w", encoding="utf-8") as f:
        f.write("window.CHINA_GEOJSON = ")
        f.write(china_raw)
        f.write(";\nwindow.WORLD_GEOJSON = ")
        f.write(world_raw)
        f.write(";\n")
    print(f"Created offline map bundle -> {maps_bundle_path}")

    payload = {
        "generated_at": "2026-12-27",
        "macro": macro,
        "hubs": hubs,
        "corridors": corridors,
        "distance_bands": bands,
        "routes": routes,
        "summary": summary,
    }
    data_bundle_path = os.path.join(WEB_DIR, "data_bundle.js")
    with open(data_bundle_path, "w", encoding="utf-8") as f:
        f.write("window.AVIATION_2019_2026 = ")
        json.dump(payload, f, ensure_ascii=False)
        f.write(";\n")
    print(f"Created web data bundle -> {data_bundle_path}")


if __name__ == "__main__":
    oa_by_iata, _ = load_ourairports()
    macro = build_macro_dataset()
    hubs = build_hub_airports_dataset(oa_by_iata)
    corridors = build_international_corridors()
    bands = build_distance_bands()
    routes = build_dynamic_routes(oa_by_iata)
    summary = run_quantitative_analysis(macro, hubs, corridors, bands, routes)
    bundle_for_web(macro, hubs, corridors, bands, routes, summary)
    print("ALL DATASETS & QUANTITATIVE ANALYSIS COMPLETED SUCCESSFULLY.")
