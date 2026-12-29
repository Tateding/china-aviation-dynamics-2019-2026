# -*- coding: utf-8 -*-
r"""
生成前端全量中英双语字典 `web/i18n_en.js`：
- 86 座中国机场官方英文全称 + 省份英文
- 83 个通航国家/地区规范英文名
- 193 处境外城市/机场规范英文名
- 150 家全球航司规范英文名
- 大洲/分类标签与 2D/3D/门户全套英文 UI 词条
"""

import csv
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
WEB_DIR = os.path.join(BASE_DIR, "web")
sys.path.insert(0, os.path.join(BASE_DIR, "scripts"))

from cn_aviation_dictionary import DEST_GEO_DICT, AIRLINE_CN_DICT
from execute_270_airport_intl_census import parse_active_mainland_airports

PROV_EN = {
    "上海": "Shanghai", "广东": "Guangdong", "北京": "Beijing", "陕西": "Shaanxi",
    "重庆": "Chongqing", "四川": "Sichuan", "浙江": "Zhejiang", "云南": "Yunnan",
    "海南": "Hainan", "福建": "Fujian", "山东": "Shandong", "湖北": "Hubei",
    "江苏": "Jiangsu", "新疆": "Xinjiang", "辽宁": "Liaoning", "河南": "Henan",
    "湖南": "Hunan", "天津": "Tianjin", "黑龙江": "Heilongjiang", "贵州": "Guizhou",
    "广西": "Guangxi", "甘肃": "Gansu", "内蒙古": "Inner Mongolia", "山西": "Shanxi",
    "安徽": "Anhui", "河北": "Hebei", "西藏": "Tibet", "吉林": "Jilin",
    "宁夏": "Ningxia", "江西": "Jiangxi", "青海": "Qinghai",
}

COUNTRY_EN = {
    "日本": "Japan", "韩国": "South Korea", "朝鲜": "North Korea",
    "泰国": "Thailand", "新加坡": "Singapore", "马来西亚": "Malaysia",
    "越南": "Vietnam", "印度尼西亚": "Indonesia", "菲律宾": "Philippines",
    "柬埔寨": "Cambodia", "老挝": "Laos", "缅甸": "Myanmar",
    "文莱": "Brunei", "东帝汶": "Timor-Leste",
    "英国": "United Kingdom", "法国": "France", "德国": "Germany",
    "荷兰": "Netherlands", "意大利": "Italy", "西班牙": "Spain",
    "葡萄牙": "Portugal", "比利时": "Belgium", "卢森堡": "Luxembourg",
    "瑞士": "Switzerland", "奥地利": "Austria", "希腊": "Greece",
    "匈牙利": "Hungary", "塞尔维亚": "Serbia", "波兰": "Poland",
    "捷克": "Czech Republic", "罗马尼亚": "Romania", "克罗地亚": "Croatia",
    "爱尔兰": "Ireland", "丹麦": "Denmark", "瑞典": "Sweden",
    "挪威": "Norway", "芬兰": "Finland", "冰岛": "Iceland",
    "俄罗斯": "Russia", "白俄罗斯": "Belarus", "蒙古": "Mongolia",
    "哈萨克斯坦": "Kazakhstan", "乌兹别克斯坦": "Uzbekistan",
    "吉尔吉斯斯坦": "Kyrgyzstan", "塔吉克斯坦": "Tajikistan",
    "土库曼斯坦": "Turkmenistan", "格鲁吉亚": "Georgia", "阿塞拜疆": "Azerbaijan",
    "阿联酋": "UAE", "卡塔尔": "Qatar", "沙特阿拉伯": "Saudi Arabia",
    "巴林": "Bahrain", "科威特": "Kuwait", "阿曼": "Oman",
    "土耳其": "Turkey", "伊朗": "Iran", "伊拉克": "Iraq", "以色列": "Israel",
    "印度": "India", "巴基斯坦": "Pakistan", "孟加拉国": "Bangladesh",
    "尼泊尔": "Nepal", "斯里兰卡": "Sri Lanka", "马尔代夫": "Maldives",
    "阿富汗": "Afghanistan", "埃及": "Egypt", "阿尔及利亚": "Algeria",
    "摩洛哥": "Morocco", "埃塞俄比亚": "Ethiopia", "肯尼亚": "Kenya",
    "坦桑尼亚": "Tanzania", "南非": "South Africa", "安哥拉": "Angola",
    "美国": "United States", "加拿大": "Canada", "墨西哥": "Mexico",
    "古巴": "Cuba", "阿根廷": "Argentina", "澳大利亚": "Australia",
    "新西兰": "New Zealand", "巴布亚新几内亚": "Papua New Guinea",
    "中国香港": "Hong Kong SAR", "中国澳门": "Macau SAR", "中国台湾": "Taiwan (China)",
}

CONT_EN = {
    "东亚": "East Asia",
    "东南亚": "Southeast Asia",
    "欧洲": "Europe",
    "欧洲/独联体": "Russia / CIS",
    "北亚/远东": "Russian Far East",
    "中亚": "Central Asia",
    "高加索": "Caucasus",
    "东亚/北亚": "Mongolia / North Asia",
    "欧亚交界": "Eurasia",
    "中东": "Middle East",
    "跨欧亚/中东": "Turkey / Eurasia",
    "南亚": "South Asia",
    "南亚/中亚": "South / Central Asia",
    "非洲": "Africa",
    "北美": "North America",
    "拉美": "Latin America",
    "大洋洲": "Oceania",
    "港澳台地区": "HK / Macau / Taiwan",
    "欧洲(中方直穿俄领空)": "Europe (CN Siberia Direct)",
    "欧洲(中欧博弈航线)": "Europe (CN-EU Shared)",
}

EXTRA_CITY_EN = {
    "务安": "Muan", "冈山": "Okayama", "克拉克": "Clark", "华沙": "Warsaw",
    "安克雷奇": "Anchorage", "檀香山（火奴鲁鲁）": "Honolulu", "哈利法克斯": "Halifax",
    "列日": "Liège", "东米德兰": "East Midlands", "比隆": "Billund",
    "乌隆他尼": "Udon Thani", "班加罗尔": "Bengaluru", "金奈": "Chennai",
    "纳沃伊": "Navoiy", "芝加哥（奥黑尔机场）": "Chicago (O'Hare)",
    "迈阿密": "Miami", "萨拉戈萨": "Zaragoza",
}

AIRPORT_EN_OVERRIDES = {
    "EHU": "Ezhou Huahu International Airport",
    "JNH": "Jiaxing Nanhu Airport",
    "HET": "Hohhot Baita / Shengle International Airport",
    "URC": "Urumqi Tianshan International Airport",
    "WUX": "Sunan Shuofang International Airport",
    "ZHA": "Zhanjiang Wuchuan International Airport",
    "LYG": "Lianyungang Huaguoshan International Airport",
    "HSN": "Zhoushan Putuoshan International Airport",
    "ENH": "Enshi Xujiaping International Airport",
    "DAT": "Datong Yungang International Airport",
    "YCU": "Yuncheng Yanhu International Airport",
    "LYI": "Linyi Qiyang International Airport",
    "BAR": "Qionghai Bo'ao International Airport",
    "KHG": "Kashgar Laining International Airport",
    "YIN": "Yining International Airport",
    "YYA": "Yueyang Sanhe Airport",
    "DLU": "Dali Fengyi Airport",
    "BPE": "Qinhuangdao Beidaihe Airport",
    "WUS": "Wuyishan Airport",
    "YIW": "Yiwu Airport",
    "XFN": "Xiangyang Liuji Airport",
}

GLOBAL_HUB_EN = {
    "法兰克福": "Frankfurt", "巴黎戴高乐": "Paris CDG", "阿姆斯特丹": "Amsterdam",
    "伊斯坦布尔": "Istanbul", "迪拜国际": "Dubai", "罗马菲乌米奇诺": "Rome Fiumicino",
    "伦敦希思罗": "London Heathrow", "慕尼黑": "Munich", "马德里": "Madrid",
    "多哈哈马德": "Doha Hamad", "新加坡樟宜": "Singapore Changi", "首尔仁川": "Seoul Incheon",
    "中国香港": "Hong Kong", "纽约肯尼迪": "New York JFK", "上海浦东": "Shanghai Pudong",
    "东京成田": "Tokyo Narita", "亚特兰大": "Atlanta", "广州白云": "Guangzhou Baiyun",
    "北京首都": "Beijing Capital", "洛杉矶": "Los Angeles", "东京羽田": "Tokyo Haneda",
    "成都天府": "Chengdu Tianfu", "深圳宝安": "Shenzhen Bao'an", "北京大兴": "Beijing Daxing",
}


def main():
    # 1. Reverse map city_cn -> English city name
    city_en = dict(EXTRA_CITY_EN)
    for en_key, (_, _, city_cn, _) in DEST_GEO_DICT.items():
        if city_cn not in city_en and not en_key.startswith("{{"):
            clean_en = en_key.replace("–", " - ").replace("-International", "").replace(" - International", "")
            city_en[city_cn] = clean_en

    # 2. Reverse map airline_cn -> English airline name
    airline_en = {
        "顺丰航空/国际全货机": "SF Airlines / Intl Freighters",
        "天津货运航空(全货机)": "Tianjin Air Cargo (Freighter)",
    }
    for en_al, cn_al in AIRLINE_CN_DICT.items():
        if cn_al not in airline_en:
            airline_en[cn_al] = en_al

    # 3. Map 86 Chinese airports IATA -> English name
    airports_276 = parse_active_mainland_airports()
    en_title_by_iata = {a["iata"]: (a["en_wiki_title"] or a["en_name_listed"] or a["iata"]) for a in airports_276}
    # Load route_map_data.js to ensure 100% coverage of all 86 airports
    raw = open(os.path.join(WEB_DIR, "route_map_data.js"), "r", encoding="utf-8").read()
    rmd = json.loads(raw.split("window.ROUTE_MAP_DATA = ", 1)[1].rstrip(";\n "))

    airport_en = {}
    for a in rmd["airports"]:
        iata = a["iata"]
        airport_en[iata] = AIRPORT_EN_OVERRIDES.get(iata) or en_title_by_iata.get(iata, iata)

    # Check coverage
    missing_cities = [c["city"] for c in rmd["cities"] if c["city"] not in city_en]
    missing_ctries = [c["country"] for c in rmd["countries"] if c["country"] not in COUNTRY_EN]
    print(f"i18n_en coverage -> Airports: {len(airport_en)}/86 | Cities: {len(city_en)} (missing {len(missing_cities)}) | Countries: {len(COUNTRY_EN)} (missing {len(missing_ctries)}) | Airlines: {len(airline_en)}")
    if missing_cities:
        print("Missing cities:", missing_cities)
    if missing_ctries:
        print("Missing countries:", missing_ctries)

    payload = {
        "airports": airport_en,
        "provinces": PROV_EN,
        "countries": COUNTRY_EN,
        "continents": CONT_EN,
        "cities": city_en,
        "airlines": airline_en,
        "global_hubs": GLOBAL_HUB_EN,
        "categories": {
            "1A": "1A Major Intl Hub (≥10 foreign cities)",
            "1B": "1B Regional Intl Airport (3–9 cities)",
            "1C": "1C 1–2 Lifeline Routes Only",
            "1D": "1D HK/Macau or All-Cargo Only (0 foreign pax)",
            "1E": "1E Named Intl · 0 Scheduled Intl Flights",
            "2A": "2A Unnamed Active Port (No 'Intl' in name)",
        },
        "macro_regions": {
            "俄罗斯": "Russia", "欧洲": "Europe", "中亚": "Central Asia",
            "中东": "Middle East", "印度": "India", "非洲": "Africa",
            "澳大利亚": "Australia", "美国": "United States", "加拿大": "Canada",
            "南美洲": "South America",
        },
    }

    out_js = os.path.join(WEB_DIR, "i18n_en.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("window.I18N_EN = ")
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print(f"Wrote {out_js} ({os.path.getsize(out_js)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
