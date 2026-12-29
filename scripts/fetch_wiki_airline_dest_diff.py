# -*- coding: utf-8 -*-
"""
2019-12 vs 2026-12 中国一二三线 26 座重点机场全量“航司 × 航点”真实明细抓取与程序化 Diff 分析器
数据源：English Wikipedia 历史版本 API (2019-12-31 快照 vs 2026-12 最新实时版)
产出：
1. data/wiki_diff/master_26_airports_2019_vs_2026_routes.csv  (数千条真实 机场-航司-航点-2019/2026状态 明细表)
2. data/wiki_diff/pvg_2019_vs_2026_full_diff.csv              (上海浦东 PVG 完整航司×航点逐条对比表)
3. data/wiki_diff/master_26_airports_diff_summary.csv / .json (26座机场一二三线全量Diff汇总：航司进退、航点增减、国际港澳台明细)
"""

import csv
import json
import os
import re
import ssl
import time
import urllib.parse
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "wiki_raw")
OUT_DIR = os.path.join(BASE_DIR, "data", "wiki_diff")
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

CTX = ssl._create_unverified_context()
UA = {
    "User-Agent": "ChinaAirportStudy/1.0 (https://github.com/china-aviation-study/airport; research@example.org) Python-urllib/3.13"
}

# (iata, tier, name_cn, title_2019, title_2026)
AIRPORTS = [
    # Tier 1
    ("PVG", "一线", "上海浦东", "Shanghai_Pudong_International_Airport", "Shanghai_Pudong_International_Airport"),
    ("SHA", "一线", "上海虹桥", "Shanghai_Hongqiao_International_Airport", "Shanghai_Hongqiao_International_Airport"),
    ("PEK", "一线", "北京首都", "Beijing_Capital_International_Airport", "Beijing_Capital_International_Airport"),
    ("PKX", "一线", "北京大兴", "Beijing_Daxing_International_Airport", "Beijing_Daxing_International_Airport"),
    ("CAN", "一线", "广州白云", "Guangzhou_Baiyun_International_Airport", "Guangzhou_Baiyun_International_Airport"),
    ("SZX", "一线", "深圳宝安", "Shenzhen_Bao'an_International_Airport", "Shenzhen_Bao'an_International_Airport"),
    # Tier 2
    ("CTU", "二线", "成都双流", "Chengdu_Shuangliu_International_Airport", "Chengdu_Shuangliu_International_Airport"),
    ("TFU", "二线", "成都天府", None, "Chengdu_Tianfu_International_Airport"),
    ("CKG", "二线", "重庆江北", "Chongqing_Jiangbei_International_Airport", "Chongqing_Jiangbei_International_Airport"),
    ("XIY", "二线", "西安咸阳", "Xi'an_Xianyang_International_Airport", "Xi'an_Xianyang_International_Airport"),
    ("KMG", "二线", "昆明长水", "Kunming_Changshui_International_Airport", "Kunming_Changshui_International_Airport"),
    ("HGH", "二线", "杭州萧山", "Hangzhou_Xiaoshan_International_Airport", "Hangzhou_Xiaoshan_International_Airport"),
    ("NKG", "二线", "南京禄口", "Nanjing_Lukou_International_Airport", "Nanjing_Lukou_International_Airport"),
    ("WUH", "二线", "武汉天河", "Wuhan_Tianhe_International_Airport", "Wuhan_Tianhe_International_Airport"),
    ("CSX", "二线", "长沙黄花", "Changsha_Huanghua_International_Airport", "Changsha_Huanghua_International_Airport"),
    ("CGO", "二线", "郑州新郑", "Zhengzhou_Xinzheng_International_Airport", "Zhengzhou_Xinzheng_International_Airport"),
    ("XMN", "二线", "厦门高崎", "Xiamen_Gaoqi_International_Airport", "Xiamen_Gaoqi_International_Airport"),
    ("TAO", "二线", "青岛(流亭→胶东)", "Qingdao_Liuting_International_Airport", "Qingdao_Jiaodong_International_Airport"),
    ("URC", "二线", "乌鲁木齐", "Ürümqi_Diwopu_International_Airport", "Ürümqi_Diwopu_International_Airport"),
    ("HRB", "二线", "哈尔滨太平", "Harbin_Taiping_International_Airport", "Harbin_Taiping_International_Airport"),
    ("TSN", "二线", "天津滨海", "Tianjin_Binhai_International_Airport", "Tianjin_Binhai_International_Airport"),
    # Tier 3 / Regional Port Airports
    ("WNZ", "三线/地级口岸", "温州龙湾", "Wenzhou_Longwan_International_Airport", "Wenzhou_Longwan_International_Airport"),
    ("NGB", "三线/地级口岸", "宁波栎社", "Ningbo_Lishe_International_Airport", "Ningbo_Lishe_International_Airport"),
    ("HFE", "三线/省会次级", "合肥新桥", "Hefei_Xinqiao_International_Airport", "Hefei_Xinqiao_International_Airport"),
    ("KHN", "三线/省会次级", "南昌昌北", "Nanchang_Changbei_International_Airport", "Nanchang_Changbei_International_Airport"),
    ("WUX", "三线/地级口岸", "无锡硕放", "Sunan_Shuofang_International_Airport", "Sunan_Shuofang_International_Airport"),
    ("YNT", "三线/地级口岸", "烟台蓬莱", "Yantai_Penglai_International_Airport", "Yantai_Penglai_International_Airport"),
    ("KWL", "三线/旅游口岸", "桂林两江", "Guilin_Liangjiang_International_Airport", "Guilin_Liangjiang_International_Airport"),
]

# Known Mainland Chinese airline keywords to distinguish domestic vs foreign/regional carriers
CN_AIRLINES_KW = [
    "9 Air", "Air Chang'an", "Air China", "Air Guilin", "Air Travel", "Beijing Capital Airlines",
    "Chengdu Airlines", "China Eastern", "China Express", "China Southern", "China United",
    "Chongqing Airlines", "Colorful Guizhou", "Dalian Airlines", "Donghai Airlines", "Fuzhou Airlines",
    "Genghis Khan Airlines", "Grand China Air", "GX Airlines", "Hainan Airlines", "Hebei Airlines",
    "Jiangxi Air", "Joy Air", "Juneyao Air", "Kunming Airlines", "Loong Air", "Lucky Air",
    "Okay Airways", "OTT Airlines", "Qingdao Airlines", "Ruili Airlines", "Shandong Airlines",
    "Shanghai Airlines", "Shenzhen Airlines", "Sichuan Airlines", "Spring Airlines", "Suparna Airlines",
    "Tianjin Airlines", "Tibet Airlines", "Urumqi Air", "West Air", "XiamenAir", "Xiamen Airlines",
    "Longjiang Airlines", "Sanya", "China Flying Dragon", "China Cargo", "SF Airlines", "YTO Cargo",
]

# Load Mainland Chinese city names from OurAirports + comprehensive Mainland city dictionary
def load_cn_cities():
    cities = set()
    oa_cn = os.path.join(BASE_DIR, "data", "cn_airports_ourairports.csv")
    if os.path.exists(oa_cn):
        with open(oa_cn, "r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                m = (row.get("municipality") or "").strip().lower()
                if m:
                    cities.add(m)
                    cities.add(m.replace(" city", "").strip())
    # Add common Wikipedia Mainland city spellings
    extras = [
        "beijing", "shanghai", "guangzhou", "shenzhen", "chengdu", "chongqing", "xi'an", "xian",
        "kunming", "hangzhou", "nanjing", "wuhan", "changsha", "zhengzhou", "xiamen", "qingdao",
        "ürümqi", "urumqi", "harbin", "tianjin", "dalian", "shenyang", "haikou", "sanya", "guiyang",
        "nanning", "fuzhou", "jinan", "hefei", "nanchang", "taiyuan", "shijiazhuang", "lanzhou",
        "hohhot", "yinchuan", "xining", "lhasa", "changchun", "ningbo", "wenzhou", "wuxi", "quanzhou",
        "yantai", "guilin", "zhuhai", "jieyang", "shantou", "nantong", "changzhou", "yangzhou",
        "xuzhou", "yancheng", "huai'an", "lianyungang", "weihai", "linyi", "jining", "dongying",
        "rizhao", "weifang", "yichang", "xiangyang", "enshi", "shiyan", "zhangjiajie", "hengyang",
        "changde", "huaihua", "yueyang", "mianyang", "yibin", "luzhou", "nanchong", "dazhou",
        "xichang", "jiuzhaigou", "daocheng", "lijiang", "xishuangbanna", "jinghong", "dali",
        "mangshi", "tengchong", "baoshan", "diqing", "shangri-la", "pu'er", "lincang", "zhaotong",
        "kashgar", "korla", "aksu", "hotan", "yining", "altay", "karamay", "hami", "kuqa",
        "tacheng", "bole", "turpan", "shihezi", "tumxuk", "shache", "ruoqiang", "qiemo",
        "hailar", "hulunbuir", "baotou", "ordos", "chifeng", "tongliao", "xilinhot", "wuhai",
        "manzhouli", "ulanhot", "bayannur", "alxa", "mudanjiang", "jiamusi", "daqing", "qiqihar",
        "heihe", "jixi", "yichun", "mohe", "yanji", "changbaishan", "baishan", "tonghua", "songyuan",
        "jinzhou", "dandong", "yingkou", "chaoyang", "anshan", "zunyi", "bijie", "tongren",
        "xingyi", "liupanshui", "anshun", "kaili", "libo", "beihai", "liuzhou", "baise", "hechi",
        "wuzhou", "yulin", "beidaihe", "qinhuangdao", "tangshan", "handan", "zhangjiakou", "chengde",
        "datong", "yuncheng", "changzhi", "linfen", "lüliang", "lvliang", "xinzhou", "wutai",
        "luoyang", "nanyang", "xinyang", "anyang", "ganzhou", "jingdezhen", "ji'an", "shangrao",
        "yichun", "huangshan", "fuyang", "chizhou", "anqing", "wuhu", "quzhou", "taizhou",
        "yiwu", "zhoushan", "wuyishan", "sanming", "liancheng", "meixian", "meizhou", "zhanjiang",
        "huizhou", "shaoguan", "qionghai", "bo'ao", "dunhuang", "jiayuguan", "tianshui", "qingyang",
        "jinchang", "zhangye", "longnan", "xiahe", "golmud", "yushu", "delinha", "golog", "qilian",
        "zhongwei", "guyuan", "nyingchi", "qamdo", "shigatse", "ngari", "hanzhong", "yan'an", "ankang",
        "puer", "shannan", "baicheng", "fuyuan", "jiagedaqi", "jinchuan", "kangding", "bazhong",
        "guangyuan", "panzhihua", "yongzhou", "chenzhou", "shaoyang", "wugang", "jingzhou", "ezhou",
        "heze", "binzhou", "dezhou", "liaocheng", "xingtai", "cangzhou", "baoding", "hengshui",
    ]
    for e in extras:
        cities.add(e)
    return cities


CN_CITIES = load_cn_cities()


def is_mainland_dest(dest_name):
    d = dest_name.lower().strip()
    # Explicitly exclude HK, Macao, Taiwan (they are Regional, NOT Mainland domestic)
    for reg in ["hong kong", "macau", "macao", "taipei", "kaohsiung", "taichung", "tainan", "hualien", "penghu", "kinmen", "songshan", "taoyuan"]:
        if reg in d:
            return False
    # Check prefix before en-dash / hyphen (e.g., "Beijing–Capital", "Chengdu–Tianfu")
    base = re.split(r"[–—\-\(]", d)[0].strip()
    if base in CN_CITIES or d in CN_CITIES:
        return True
    # Check common multi-word Mainland names
    for c in ["beijing", "shanghai", "chengdu", "qingdao", "urumqi", "ürümqi", "xishuangbanna", "zhangjiajie", "changbaishan", "jiuzhaigou"]:
        if d.startswith(c):
            return True
    return False


def is_hk_mo_tw(dest_name):
    d = dest_name.lower()
    return any(k in d for k in ["hong kong", "macau", "macao", "taipei", "kaohsiung", "taichung", "tainan", "hualien", "taoyuan", "songshan"])


def is_cn_airline(airline_name):
    low = airline_name.lower()
    for kw in CN_AIRLINES_KW:
        if kw.lower() in low:
            return True
    return False


def fetch_wikitext(iata, year_label, title, rvstart=None):
    if not title:
        return None, ""
    cache_path = os.path.join(RAW_DIR, f"{iata}_{year_label}.json")
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            cached = json.load(f)
            return cached.get("timestamp"), cached.get("content", "")

    enc_title = urllib.parse.quote(title)
    url = (
        f"https://en.wikipedia.org/w/api.php?action=query&redirects=1"
        f"&prop=revisions&titles={enc_title}&rvprop=timestamp|content&rvslots=main&rvlimit=1&format=json"
    )
    if rvstart:
        url += f"&rvstart={rvstart}&rvdir=older"

    req = urllib.request.Request(url, headers=UA)
    data = json.loads(urllib.request.urlopen(req, timeout=20, context=CTX).read().decode("utf-8"))
    pages = data.get("query", {}).get("pages", {})
    p = next(iter(pages.values()))
    revs = p.get("revisions", [])
    if not revs:
        return None, ""
    rev = revs[0]
    ts = rev["timestamp"]
    content = rev["slots"]["main"]["*"]
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump({"timestamp": ts, "title": p.get("title", title), "content": content}, f, ensure_ascii=False)
    time.sleep(0.35)
    return ts, content


def clean_wiki_markup(text):
    # Remove <ref ...>...</ref> and self-closing <ref .../>
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S | re.I)
    text = re.sub(r"<ref[^>]*/\s*>", "", text, flags=re.I)
    # Remove HTML comments
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    # Remove {{efn|...}}, {{cn|...}}, {{citation needed...}}, {{small|...}}
    for _ in range(3):
        text = re.sub(r"\{\{(?:efn|cn|citation needed|verify|update|clarify|anchor|nowrap|small|abbr)[^\{\}]*\}\}", "", text, flags=re.I)
    # Convert [[Target|Display]] -> Display, [[Target]] -> Target
    text = re.sub(r"\[\[[^\]\|]+\|([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    # Strip bold/italic & HTML tags
    text = re.sub(r"'{2,}", "", text)
    text = re.sub(r"<br\s*/?>", ", ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    # Remove footnote brackets [a], [1]
    text = re.sub(r"\[[^\]]*\]", "", text)
    return text.strip()


def normalize_airline(name):
    name = clean_wiki_markup(name)
    name = re.sub(r"\s*\(.*?\)", "", name).strip()
    name = re.sub(r"\s+", " ", name)
    # Normalize minor naming variations between 2019 & 2026
    aliases = {
        "XiamenAir": "XiamenAir",
        "Xiamen Airlines": "XiamenAir",
        "Juneyao Airlines": "Juneyao Air",
        "Juneyao Air": "Juneyao Air",
        "Spring Airlines": "Spring Airlines",
        "China Eastern Airlines": "China Eastern Airlines",
        "China Southern Airlines": "China Southern Airlines",
        "Shanghai Airlines": "Shanghai Airlines",
        "AirAsia X": "AirAsia X",
        "Thai AirAsia X": "Thai AirAsia X",
        "LOT Polish Airlines": "LOT Polish Airlines",
        "Scandinavian Airlines": "Scandinavian Airlines (SAS)",
        "SAS": "Scandinavian Airlines (SAS)",
        "British Airways": "British Airways",
        "Virgin Atlantic": "Virgin Atlantic",
        "Lufthansa": "Lufthansa",
        "Finnair": "Finnair",
        "Cathay Dragon": "Cathay Dragon (merged into Cathay Pacific)",
    }
    return aliases.get(name, name)


def normalize_dest(d):
    d = d.strip()
    # Strip prefixes like "Seasonal:", "Charter:", "Seasonal charter:", "Begins ...", "Resumes ..."
    d = re.sub(r"^(?:Seasonal\s+charter|Seasonal|Charter|Regular\s+charter)\s*:\s*", "", d, flags=re.I)
    # Remove trailing notes in parentheses like (begins ...), (ends ...), (resumes ...), (suspended)
    d = re.sub(r"\s*\([^\)]*(?:begin|end|resume|suspend|effect|charter|seasonal|via|stop)[^\)]*\)", "", d, flags=re.I)
    d = d.strip(" ,;.*•·")
    # Standardize dash
    d = d.replace(" - ", "–").replace("—", "–")
    d = re.sub(r"\s+", " ", d)
    # Normalize common 2019 vs 2026 airport suffix differences
    d = re.sub(r"^Beijing–Capital$", "Beijing–Capital", d)
    d = re.sub(r"^Moscow–Sheremetyevo$", "Moscow–Sheremetyevo", d)
    d = re.sub(r"^Seoul–Incheon$", "Seoul–Incheon", d)
    d = re.sub(r"^Tokyo–Narita$", "Tokyo–Narita", d)
    d = re.sub(r"^Tokyo–Haneda$", "Tokyo–Haneda", d)
    d = re.sub(r"^Osaka–Kansai$", "Osaka–Kansai", d)
    d = re.sub(r"^Bangkok–Suvarnabhumi$", "Bangkok–Suvarnabhumi", d)
    d = re.sub(r"^Bangkok–Don Mueang$", "Bangkok–Don Mueang", d)
    d = re.sub(r"^Kuala Lumpur–International$", "Kuala Lumpur–International", d)
    d = re.sub(r"^London–Heathrow$", "London–Heathrow", d)
    d = re.sub(r"^Paris–Charles de Gaulle$", "Paris–Charles de Gaulle", d)
    d = re.sub(r"^New York–JFK$", "New York–JFK", d)
    d = re.sub(r"^Taipei–Taoyuan$", "Taipei–Taoyuan", d)
    d = re.sub(r"^Taipei–Songshan$", "Taipei–Songshan", d)
    return d


def extract_airport_dest_blocks(sec):
    """Balanced-brace extraction of all {{Airport destination list ...}} blocks."""
    # First remove refs and comments so braces inside refs don't interfere
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", sec, flags=re.S | re.I)
    s = re.sub(r"<ref[^>]*/\s*>", "", s, flags=re.I)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    blocks = []
    for m in re.finditer(r"\{\{\s*Airport[- ]dest(?:ination)?[- ]list", s, re.I):
        start = m.end()
        depth = 2
        i = start
        n = len(s)
        while i < n - 1 and depth > 0:
            if s[i : i + 2] == "{{":
                depth += 2
                i += 2
            elif s[i : i + 2] == "}}":
                depth -= 2
                i += 2
            else:
                i += 1
        blocks.append(s[start : max(start, i - 2)])
    return blocks


def parse_passenger_section(wikitext):
    if not wikitext:
        return []
    m = re.search(r"==\s*Airlines and destinations\s*==(.*?)(?=\n==[^=])", wikitext, re.S | re.I)
    if not m:
        return []
    sec = m.group(1)
    # Isolate Passenger subsection (stop at === Cargo === or === Statistics ===)
    mc = re.search(r"===\s*Cargo\s*===", sec, re.I)
    if mc:
        sec = sec[: mc.start()]

    pairs = []

    def protect_links(match):
        return match.group(0).replace("|", "§§PIPE§§")

    # Method 1: Balanced-brace {{Airport destination list | Airline | Dests | ... }}
    blocks = extract_airport_dest_blocks(sec)
    for body in blocks:
        body_safe = re.sub(r"\[\[[^\]]+\]\]", protect_links, body)
        for _ in range(3):
            body_safe = re.sub(r"\{\{[^\{\}]+\}\}", protect_links, body_safe)

        tokens = [t.strip() for t in body_safe.split("|") if t.strip()]
        i = 0
        while i + 1 < len(tokens):
            a_raw = tokens[i].replace("§§PIPE§§", "|")
            d_raw = tokens[i + 1].replace("§§PIPE§§", "|")
            if "=" in a_raw and not a_raw.startswith("[["):
                i += 1
                continue
            airline = normalize_airline(a_raw)
            dests_text = clean_wiki_markup(d_raw)
            if airline and len(airline) < 60:
                for chunk in re.split(r"[,;\n]", dests_text):
                    dest = normalize_dest(chunk)
                    if dest and len(dest) >= 2 and len(dest) <= 55 and not re.match(r"^(and|or|\d+|effective|begins|resumes|ends)", dest, re.I):
                        pairs.append((airline, dest))
            i += 2
    if pairs:
        return pairs

    # Method 2: Standard Wikitable {| ... |- | Airline || Destinations
    rows = re.split(r"\n\|-", sec)
    for row in rows[1:]:
        row_clean = re.sub(r"<ref[^>]*>.*?</ref>", "", row, flags=re.S | re.I)
        row_clean = re.sub(r"<ref[^>]*/\s*>", "", row_clean, flags=re.I)
        row_clean = re.sub(r"<!--.*?-->", "", row_clean, flags=re.S)
        row_safe = re.sub(r"\[\[[^\]]+\]\]", protect_links, row_clean)
        row_safe = re.sub(r"\{\{[^\{\}]+\}\}", protect_links, row_safe)
        cells = [c.strip() for c in re.split(r"\|\||\n\|", row_safe) if c.strip() and not c.strip().startswith("!")]
        if len(cells) >= 2:
            a_raw = cells[0].lstrip("| ").replace("§§PIPE§§", "|")
            d_raw = cells[1].replace("§§PIPE§§", "|")
            if "style=" in a_raw or "rowspan" in a_raw:
                a_raw = a_raw.split("|")[-1]
            airline = normalize_airline(a_raw)
            dests_text = clean_wiki_markup(d_raw)
            if airline and len(airline) < 60 and airline.lower() not in ("airlines", "airline"):
                for chunk in re.split(r"[,;\n]", dests_text):
                    dest = normalize_dest(chunk)
                    if dest and len(dest) >= 2 and len(dest) <= 55 and not re.match(r"^(and|or|\d+|effective|begins|resumes|ends)", dest, re.I):
                        pairs.append((airline, dest))

    return pairs


def run_all():
    master_rows = []
    summaries = []

    for iata, tier, name_cn, t19, t26 in AIRPORTS:
        try:
            ts19, txt19 = fetch_wikitext(iata, "2019", t19, "2019-12-31T23:59:59Z") if t19 else (None, "")
            ts26, txt26 = fetch_wikitext(iata, "2026", t26, None) if t26 else (None, "")
        except Exception as e:
            print(f"WARN failed {iata}: {e}")
            continue

        p19 = set(parse_passenger_section(txt19))
        p26 = set(parse_passenger_section(txt26))

        a19 = {a for a, _ in p19}
        a26 = {a for a, _ in p26}
        fa19 = {a for a in a19 if not is_cn_airline(a)}
        fa26 = {a for a in a26 if not is_cn_airline(a)}

        d19 = {d for _, d in p19}
        d26 = {d for _, d in p26}

        intl19 = {d for d in d19 if not is_mainland_dest(d)}
        intl26 = {d for d in d26 if not is_mainland_dest(d)}
        reg19 = {d for d in d19 if is_hk_mo_tw(d)}
        reg26 = {d for d in d26 if is_hk_mo_tw(d)}

        exited_airlines = sorted(a19 - a26)
        entered_airlines = sorted(a26 - a19)
        exited_foreign = sorted(fa19 - fa26)
        entered_foreign = sorted(fa26 - fa19)
        lost_intl = sorted(intl19 - intl26)
        gained_intl = sorted(intl26 - intl19)

        summaries.append({
            "iata": iata,
            "tier": tier,
            "name_cn": name_cn,
            "ts_2019": (ts19 or "")[:10],
            "ts_2026": (ts26 or "")[:10],
            "airlines_2019": len(a19),
            "airlines_2026": len(a26),
            "foreign_airlines_2019": len(fa19),
            "foreign_airlines_2026": len(fa26),
            "dests_total_2019": len(d19),
            "dests_total_2026": len(d26),
            "intl_reg_dests_2019": len(intl19),
            "intl_reg_dests_2026": len(intl26),
            "intl_reg_delta": len(intl26) - len(intl19),
            "hk_mo_tw_dests_2019": len(reg19),
            "hk_mo_tw_dests_2026": len(reg26),
            "pairs_2019": len(p19),
            "pairs_2026": len(p26),
            "exited_foreign_airlines": " | ".join(exited_foreign[:15]),
            "entered_foreign_airlines": " | ".join(entered_foreign[:15]),
            "lost_intl_dests": " | ".join(lost_intl[:20]),
            "gained_intl_dests": " | ".join(gained_intl[:20]),
        })

        all_pairs = sorted(p19 | p26)
        pvg_rows = []
        for a, d in all_pairs:
            in19 = (a, d) in p19
            in26 = (a, d) in p26
            status = "Retained(2019&2026)" if (in19 and in26) else ("Dropped(仅2019有)" if in19 else "Added(2026新增)")
            scope = "港澳台地区" if is_hk_mo_tw(d) else ("国内内地" if is_mainland_dest(d) else "国际航点")
            row = {
                "airport_iata": iata,
                "tier": tier,
                "airport_cn": name_cn,
                "airline": a,
                "airline_type": "内地航司" if is_cn_airline(a) else "外航/港澳台航司",
                "destination": d,
                "dest_scope": scope,
                "in_2019": 1 if in19 else 0,
                "in_2026": 1 if in26 else 0,
                "diff_status": status,
            }
            master_rows.append(row)
            if iata == "PVG":
                pvg_rows.append(row)

        if iata == "PVG" and pvg_rows:
            pvg_csv = os.path.join(OUT_DIR, "pvg_2019_vs_2026_full_diff.csv")
            with open(pvg_csv, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=list(pvg_rows[0].keys()))
                w.writeheader()
                w.writerows(pvg_rows)

        print(
            f"{iata:4s} ({name_cn:8s}): Airlines {len(a19):3d}->{len(a26):3d} (Foreign {len(fa19):2d}->{len(fa26):2d}) | "
            f"Dests {len(d19):3d}->{len(d26):3d} | Intl+Reg {len(intl19):3d}->{len(intl26):3d} (HK/MO/TW {len(reg19)}->{len(reg26)})"
        )

    # Save master CSV and summary CSV/JSON
    if master_rows:
        m_csv = os.path.join(OUT_DIR, "master_26_airports_2019_vs_2026_routes.csv")
        with open(m_csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(master_rows[0].keys()))
            w.writeheader()
            w.writerows(master_rows)
        print(f"Saved master routes table: {len(master_rows)} Airline-Destination rows -> {m_csv}")

    if summaries:
        s_csv = os.path.join(OUT_DIR, "master_26_airports_diff_summary.csv")
        with open(s_csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(summaries[0].keys()))
            w.writeheader()
            w.writerows(summaries)
        s_json = os.path.join(OUT_DIR, "master_26_airports_diff_summary.json")
        with open(s_json, "w", encoding="utf-8") as f:
            json.dump(summaries, f, ensure_ascii=False, indent=2)
        print(f"Saved summary for {len(summaries)} airports -> {s_csv}")


if __name__ == "__main__":
    run_all()
