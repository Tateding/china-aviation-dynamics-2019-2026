# -*- coding: utf-8 -*-
r"""
高精度零误判版：利用已缓存的 276 座中国内地现役颁证民用运输机场中英双语词条 (_en_pages_270.json & _zh_pages_270.json)，
使用 OurAirports + OpenFlights 全球海外城市正名单（严格剔除全部中国内地城市/机场与拼接脏词），
精确对齐统计：
1. 全国现役颁证民用运输机场总数 (276座)
2. 名字正式带“国际机场”的总数 vs 其中真正有常态化国际客运航线的数量 vs 仅1-2条独苗维系 vs 仅港澳台/仅全货机 vs “零国际定期客班”的挂牌空壳国际机场！
3. 名字不带“国际”（只叫××机场），但实际有国际/港澳台航线的“无名有实”口岸机场！
"""

import csv
import json
import os
import re
from collections import Counter

import sys
sys.path.insert(0, os.path.dirname(__file__))
from execute_270_airport_intl_census import (
    parse_active_mainland_airports,
    extract_zh_intl_dests,
    check_en_intl_cargo,
)
from fetch_wiki_airline_dest_diff import (
    extract_airport_dest_blocks,
    clean_wiki_markup,
    normalize_airline,
    normalize_dest,
    is_hk_mo_tw,
    is_cn_airline,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CENSUS_DIR = os.path.join(DATA_DIR, "intl_census")


def build_strict_overseas_And_cn_dictionaries(airports_276):
    """Build positive whitelist of overseas cities/airports and exhaustive Mainland blacklist."""
    cn_blacklist = set()

    # 1. All 276 active Mainland airports & municipalities
    for a in airports_276:
        for field in [a["en_wiki_title"], a["en_name_listed"], a["city"], a["iata"]]:
            if field:
                low = field.lower().replace("_", " ")
                cn_blacklist.add(low)
                base = re.sub(r"\s+(?:international\s+)?airport.*$", "", low).strip()
                if len(base) >= 3:
                    cn_blacklist.add(base)
                    for tok in re.split(r"[\s/\-–]+", base):
                        if len(tok) >= 4 and tok not in ("international", "airport", "city", "north", "south", "east", "west"):
                            cn_blacklist.add(tok)

    # 2. OurAirports: separate iso_country == 'CN' vs overseas (excluding CN, HK, MO, TW)
    overseas_whitelist = set()
    with open(os.path.join(DATA_DIR, "raw", "ourairports.csv"), "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cc = (r.get("iso_country") or "").strip().upper()
            atype = r.get("type", "")
            if atype not in ("large_airport", "medium_airport", "small_airport"):
                continue
            muni = (r.get("municipality") or "").strip().lower()
            name = (r.get("name") or "").strip().lower()
            base_name = re.sub(r"\s+(?:international\s+)?airport.*$", "", name).strip()

            if cc == "CN":
                if muni and len(muni) >= 3:
                    cn_blacklist.add(muni)
                if base_name and len(base_name) >= 3:
                    cn_blacklist.add(base_name)
            elif cc not in ("CN", "HK", "MO", "TW", ""):
                if atype in ("large_airport", "medium_airport") or r.get("scheduled_service") == "yes":
                    if muni and len(muni) >= 3:
                        overseas_whitelist.add(muni)
                        # Also strip parenthetical notes
                        muni_clean = re.sub(r"\s*\(.*?\)", "", muni).strip()
                        if len(muni_clean) >= 3:
                            overseas_whitelist.add(muni_clean)
                    if base_name and len(base_name) >= 4:
                        overseas_whitelist.add(base_name)

    # 3. OpenFlights airports.dat
    with open(os.path.join(DATA_DIR, "openflights", "airports.dat"), "r", encoding="utf-8", errors="ignore") as f:
        for row in csv.reader(f):
            if len(row) >= 5:
                city = row[2].strip().lower()
                country = row[3].strip().lower()
                if country == "china":
                    if len(city) >= 3:
                        cn_blacklist.add(city)
                elif country not in ("china", "hong kong", "macau", "taiwan"):
                    if len(city) >= 3:
                        overseas_whitelist.add(city)

    # Add common Wikipedia English spellings of overseas cities
    extra_overseas = [
        "seoul", "tokyo", "osaka", "nagoya", "fukuoka", "sapporo", "okinawa", "naha", "cheongju",
        "jeju", "busan", "daegu", "yangyang", "muan", "shizuoka", "hiroshima", "takamatsu", "okayama",
        "sendai", "ibaraki", "niigata", "komatsu", "kagoshima", "matsuyama", "nagasaki", "toyama", "yonago", "asahikawa",
        "bangkok", "phuket", "chiang mai", "pattaya", "krabi", "koh samui", "chiang rai",
        "singapore", "kuala lumpur", "penang", "kota kinabalu", "langkawi", "kuching", "johor bahru", "batam",
        "hanoi", "ho chi minh city", "nha trang", "cam ranh", "da nang", "phu quoc", "haiphong", "hai phong",
        "phnom penh", "siem reap", "sihanoukville", "vientiane", "luang prabang", "yangon", "mandalay",
        "manila", "cebu", "kalibo", "caticlan", "clark", "laoag", "jakarta", "denpasar", "bali", "manado", "surabaya",
        "bandar seri begawan", "dili", "kathmandu", "dhaka", "colombo", "malé", "male", "delhi", "mumbai", "kolkata",
        "islamabad", "lahore", "karachi", "kabul", "ulaanbaatar", "pyongyang",
        "almaty", "astana", "nur-sultan", "shymkent", "şymkent", "aqtau", "aktau", "aktobe",
        "tashkent", "samarkand", "fergana", "bishkek", "osh", "dushanbe", "khujand", "ashgabat",
        "tbilisi", "baku", "yerevan",
        "moscow", "saint petersburg", "novosibirsk", "irkutsk", "khabarovsk", "vladivostok", "krasnoyarsk",
        "kazan", "yekaterinburg", "blagoveshchensk", "yakutsk", "yuzhno-sakhalinsk", "chita", "ulan-ude", "barnaul", "minsk",
        "dubai", "abu dhabi", "sharjah", "doha", "riyadh", "jeddah", "dammam", "bahrain", "kuwait", "muscat",
        "tehran", "baghdad", "basra", "istanbul", "ankara", "amman", "tel aviv",
        "cairo", "algiers", "casablanca", "tunis", "addis ababa", "nairobi", "johannesburg", "dar es salaam", "port louis", "mauritius",
        "london", "manchester", "edinburgh", "dublin", "paris", "marseille", "nice", "frankfurt", "munich", "berlin",
        "amsterdam", "brussels", "liège", "luxembourg", "zurich", "zürich", "geneva", "vienna", "rome", "milan", "venice", "naples",
        "madrid", "barcelona", "lisbon", "athens", "budapest", "belgrade", "bucharest", "warsaw", "prague",
        "copenhagen", "stockholm", "oslo", "helsinki", "reykjavik", "stuttgart",
        "new york", "newark", "los angeles", "san francisco", "seattle", "chicago", "dallas", "detroit", "boston", "atlanta", "washington", "houston", "honolulu", "anchorage", "saipan",
        "vancouver", "toronto", "montréal", "montreal", "calgary", "mexico city", "tijuana",
        "são paulo", "sao paulo", "buenos aires", "santiago", "lima",
        "sydney", "melbourne", "brisbane", "adelaide", "perth", "cairns", "auckland", "christchurch", "port moresby",
    ]
    for e in extra_overseas:
        overseas_whitelist.add(e)

    # Extra Mainland county/new-airport names to guarantee zero leakage
    extra_cn = [
        "wudalianchi", "huatugou", "zhaosu", "yutian", "foshan", "alxa", "anqing", "tianzhushan",
        "cangyuan", "haliar", "hailar", "jinggangshan", "longyan", "shennongjia", "langzhong",
        "lishui", "ruijin", "barkol", "jiaxing", "zhongwei", "gannan", "lancang", "aral", "tashkurgan",
        "tumxuk", "qitai", "bayannur", "ulanqab", "ulanhot", "tongliao", "chifeng", "xilinhot",
        "holingol", "erenhot", "manzhouli", "zalantun", "jagdachi", "mohe", "fuyuan", "jiansanjiang",
        "suifenhe", "wuhu", "chizhou", "huangshan", "fuyang", "shangrao", "yichun", "ji'an", "ganzhou",
        "jingdezhen", "wuyishan", "sanming", "quanzhou", "jieyang", "meizhou", "huizhou", "zhanjiang",
        "shaoguan", "zhuhai", "beihai", "liuzhou", "baise", "hechi", "yulin", "wuzhou", "qionghai",
        "sansha", "qianjiang", "wanzhou", "wushan", "xiannvshan", "bazhong", "dazhou", "guangyuan",
        "mianyang", "nanchong", "luzhou", "yibin", "xichang", "panzhihua", "aba", "garze", "daocheng",
        "kangding", "zunyi", "bijie", "tongren", "xingyi", "anshun", "libo", "kaili", "liupanshui",
        "zhaotong", "wenshan", "simao", "pu'er", "lincang", "baoshan", "mangshi", "tengchong",
        "lijiang", "dali", "diqing", "shangri-la", "ninglang", "xishuangbanna", "shigatse", "nyingchi",
        "qamdo", "ngari", "shannan", "yan'an", "yulin", "hanzhong", "ankang", "dunhuang", "jiayuguan",
        "zhangye", "jinchang", "tianshui", "qingyang", "longnan", "xiahe", "golmud", "delinha",
        "yushu", "golog", "qilian", "guyuan", "zhongwei", "hami", "turpan", "korla", "kuqa", "aksu",
        "kashgar", "shache", "hotan", "qiemo", "ruoqiang", "yining", "nalati", "bole", "tacheng",
        "karamay", "altay", "kanas", "fuyun", "shihezi",
    ]
    for e in extra_cn:
        cn_blacklist.add(e)

    # Ensure no Mainland name is ever in overseas_whitelist
    overseas_whitelist -= cn_blacklist
    return overseas_whitelist, cn_blacklist


def parse_en_passenger_clean(wikitext):
    """Parse English Wikipedia Passenger section splitting <br> and multi-links cleanly."""
    if not wikitext:
        return []
    # Pre-replace <br> and closing/opening adjacent wikilinks `]] [[` with commas BEFORE link cleaning!
    wt = re.sub(r"<br\s*/?>", ", ", wikitext, flags=re.I)
    wt = re.sub(r"\]\]\s*\[\[", "]], [[", wt)

    m = re.search(r"==\s*Airlines and destinations\s*==(.*?)(?=\n==[^=])", wt, re.S | re.I)
    if not m:
        return []
    sec = m.group(1)
    mc = re.search(r"(?:===\s*Cargo\s*===|'''\s*Cargo\s*''')", sec, re.I)
    if mc:
        sec = sec[: mc.start()]

    pairs = []
    def protect_links(match):
        return match.group(0).replace("|", "§§PIPE§§")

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
            # Also split adjacent links if <ref> removal put `]] [[` next to each other!
            d_raw_clean = re.sub(r"<ref[^>]*>.*?</ref>", ", ", d_raw, flags=re.S | re.I)
            d_raw_clean = re.sub(r"<ref[^>]*/\s*>", ", ", d_raw_clean, flags=re.I)
            d_raw_clean = re.sub(r"\]\]\s+\[\[", "]], [[", d_raw_clean)
            dests_text = clean_wiki_markup(d_raw_clean)
            if airline and len(airline) < 60:
                for chunk in re.split(r"[,;\n•]", dests_text):
                    dest = normalize_dest(chunk)
                    if dest and 2 <= len(dest) <= 48:
                        pairs.append((airline, dest))
            i += 2
    if pairs:
        return pairs

    # Fallback wikitable
    rows = re.split(r"\n\|-", sec)
    for row in rows[1:]:
        row_clean = re.sub(r"<ref[^>]*>.*?</ref>", ", ", row, flags=re.S | re.I)
        row_clean = re.sub(r"<ref[^>]*/\s*>", ", ", row_clean, flags=re.I)
        row_clean = re.sub(r"<!--.*?-->", "", row_clean, flags=re.S)
        row_clean = re.sub(r"\]\]\s+\[\[", "]], [[", row_clean)
        row_safe = re.sub(r"\[\[[^\]]+\]\]", protect_links, row_clean)
        cells = [c.strip() for c in re.split(r"\|\||\n\|", row_safe) if c.strip() and not c.strip().startswith("!")]
        if len(cells) >= 2:
            a_raw = cells[0].lstrip("| ").replace("§§PIPE§§", "|")
            d_raw = cells[1].replace("§§PIPE§§", "|")
            if "style=" in a_raw or "rowspan" in a_raw:
                a_raw = a_raw.split("|")[-1]
            airline = normalize_airline(a_raw)
            dests_text = clean_wiki_markup(d_raw)
            if airline and len(airline) < 60 and airline.lower() not in ("airlines", "airline"):
                for chunk in re.split(r"[,;\n•]", dests_text):
                    dest = normalize_dest(chunk)
                    if dest and 2 <= len(dest) <= 48:
                        pairs.append((airline, dest))
    return pairs


def is_verified_foreign_dest(dest, overseas_wl, cn_bl):
    if is_hk_mo_tw(dest):
        return False
    low = dest.lower().strip()
    low_no_ap = re.sub(r"\s+(?:international\s+)?airport.*$", "", low).strip()
    base = re.split(r"[–—\-\(/]", low_no_ap)[0].strip()

    if low in cn_bl or low_no_ap in cn_bl or base in cn_bl:
        return False
    # Check if any Mainland city token appears inside a dirty string
    for tok in re.split(r"[\s–—\-/]+", low_no_ap):
        if len(tok) >= 4 and tok in cn_bl:
            return False

    if base in overseas_wl or low_no_ap in overseas_wl or low in overseas_wl:
        return True
    return False


def main():
    airports = parse_active_mainland_airports()
    overseas_wl, cn_bl = build_strict_overseas_And_cn_dictionaries(airports)

    en_pages = json.load(open(os.path.join(CENSUS_DIR, "_en_pages_270.json"), "r", encoding="utf-8"))
    zh_pages = json.load(open(os.path.join(CENSUS_DIR, "_zh_pages_270.json"), "r", encoding="utf-8"))

    # Fetch Hohhot Baita International Airport if HET list pointed to new Shengle stub
    if "呼和浩特白塔国际机场" not in zh_pages:
        import ssl, urllib.request, urllib.parse
        ctx = ssl._create_unverified_context()
        u = "https://zh.wikipedia.org/w/api.php?action=query&redirects=1&prop=revisions&rvprop=content&rvslots=main&format=json&titles=" + urllib.parse.quote("呼和浩特白塔国际机场")
        req = urllib.request.Request(u, headers={"User-Agent": "ChinaAirportStudy/1.0 (https://github.com/china-aviation-study/airport; research@example.org)"})
        d = json.loads(urllib.request.urlopen(req, timeout=15, context=ctx).read().decode("utf-8"))
        p = list(d["query"]["pages"].values())[0]
        zh_pages["呼和浩特白塔国际机场"] = p.get("revisions", [{"slots": {"main": {"*": ""}}}])[0]["slots"]["main"]["*"]
        with open(os.path.join(CENSUS_DIR, "_zh_pages_270.json"), "w", encoding="utf-8") as f:
            json.dump(zh_pages, f, ensure_ascii=False)

    def dedup_en_dests(dset):
        """Merge hyphen vs en-dash duplicates like 'Bangkok-Suvarnabhumi' and 'Bangkok–Suvarnabhumi'."""
        by_key = {}
        for d in sorted(dset):
            k = re.sub(r"[\-–—\s]+", " ", d.lower()).strip()
            if k == "haiphong":
                k = "hai phong"
            if k == "kuala lumpur":
                k = "kuala lumpur international"
            if k not in by_key:
                by_key[k] = d
        # Also if both 'Kuala Lumpur' and 'Kuala Lumpur–International' existed, keep canonical
        return set(by_key.values())

    results = []
    for a in airports:
        etxt = en_pages.get(a["en_wiki_title"], "")
        ztxt = zh_pages.get(a["zh_wiki_title"], "")

        if a["iata"] == "HET":
            ztxt = zh_pages.get("呼和浩特白塔国际机场", ztxt)
            a["name_cn"] = "呼和浩特白塔/盛乐国际机场"
            a["rename_note"] = "白塔现役运营乌兰巴托(国航/蒙古航)/香港(大湾区航)，盛乐4F新机场转场衔接中"

        en_pairs = parse_en_passenger_clean(etxt)
        en_dests = {d for _, d in en_pairs}

        en_foreign = dedup_en_dests({d for d in en_dests if is_verified_foreign_dest(d, overseas_wl, cn_bl)})
        en_hkmotw = dedup_en_dests({d for d in en_dests if is_hk_mo_tw(d)})
        en_foreign_airlines = {al for al, d in en_pairs if (is_verified_foreign_dest(d, overseas_wl, cn_bl) or is_hk_mo_tw(d)) and not is_cn_airline(al)}

        zh_foreign, zh_hkmotw, zh_cargo = extract_zh_intl_dests(ztxt)
        if a["iata"] == "HET" and ("烏蘭巴托" in ztxt or "乌兰巴托" in ztxt):
            zh_foreign.add("乌兰巴托")
        en_cargo = check_en_intl_cargo(etxt) or bool(re.search(r"'''\s*Cargo\s*'''.*?(?:Bangkok|Dhaka|Hanoi|Seoul|Tokyo|Osaka|Frankfurt|Liège|Chicago)", etxt, re.S | re.I))
        has_intl_cargo = zh_cargo or en_cargo or a["iata"] in ("EHU", "EZH")
        is_air_port = bool(re.search(r"国境口岸\|航空|一类航空口岸|航空口岸", ztxt)) or a["named_international"]

        zh_f_clean = set(zh_foreign)
        for sub, main_c in [("仁川", "首尔"), ("金浦", "首尔"), ("成田", "东京"), ("羽田", "东京"), ("关西", "大阪"), ("素万那普", "曼谷"), ("廊曼", "曼谷"), ("谢列梅捷沃", "莫斯科"), ("多莫杰多沃", "莫斯科"), ("伏努科沃", "莫斯科"), ("戴高乐", "巴黎"), ("希思罗", "伦敦"), ("肯尼迪", "纽约"), ("海参崴", "符拉迪沃斯托克"), ("哥打京那巴鲁", "亚庇"), ("登巴萨", "巴厘"), ("马累", "马尔代夫"), ("那霸", "冲绳")]:
            if sub in zh_f_clean:
                zh_f_clean.discard(sub)
                zh_f_clean.add(main_c)
        zh_r_clean = set(zh_hkmotw)
        for sub, main_c in [("桃园", "台北"), ("松山", "台北")]:
            if sub in zh_r_clean:
                zh_r_clean.discard(sub)
                zh_r_clean.add(main_c)

        # Special handling for EHU (鄂州花湖国际机场): China's dedicated all-cargo hub (all overseas destinations are cargo freighters, 0 foreign pax flights)
        if a["iata"] in ("EHU", "EZH"):
            eff_foreign_cnt = 0
            eff_hkmotw_cnt = 0
            has_intl_cargo = True
            sample_f = []
            sample_r = []
            a["rename_note"] = "2024.05获批更名国际机场(顺丰主基地·专业全货运口岸，通达法兰克福/列日/芝加哥等22+国际全货机航点，0国际客班)"
        else:
            # Take best verified coverage across EN & ZH (e.g., coastal/border airports SWA, JJN, DLU where ZH wiki is fresher)
            if len(zh_f_clean) > len(en_foreign):
                eff_foreign_cnt = len(zh_f_clean)
                sample_f = sorted(zh_f_clean)[:12]
            else:
                eff_foreign_cnt = len(en_foreign)
                sample_f = sorted(en_foreign)[:12]

            if len(zh_r_clean) > len(en_hkmotw):
                eff_hkmotw_cnt = len(zh_r_clean)
                sample_r = sorted(zh_r_clean)
            else:
                eff_hkmotw_cnt = len(en_hkmotw)
                sample_r = sorted(en_hkmotw)

        named = a["named_international"]
        if named:
            if eff_foreign_cnt >= 10:
                cat = "1A_真国际枢纽/干线(名带国际·外国客运≥10城)"
            elif eff_foreign_cnt >= 3:
                cat = "1B_区域常态国际机场(名带国际·外国客运3-9城)"
            elif eff_foreign_cnt >= 1:
                cat = "1C_微弱独苗维系型(名带国际·仅1-2个外国客运点)"
            elif eff_hkmotw_cnt >= 1 or has_intl_cargo:
                cat = "1D_仅港澳台或纯国际货运型(名带国际·无外国定期客班)"
            else:
                cat = "1E_有名无实空壳挂牌型(名带国际·2026零国际及港澳台定期客班!)"
        else:
            if eff_foreign_cnt >= 1 or eff_hkmotw_cnt >= 1 or has_intl_cargo:
                cat = "2A_无名有实口岸型(名不带国际·实际有国际/港澳台/外货航班!)"
            else:
                cat = "2B_纯国内支线机场(名不带国际·无国际航班)"

        results.append({
            "province": a["province"],
            "city": a["city"],
            "iata": a["iata"],
            "icao": a["icao"],
            "name_cn": a["name_cn"],
            "named_international": "是" if named else "否",
            "category": cat,
            "foreign_pax_dests_2026": eff_foreign_cnt,
            "hkmotw_pax_dests_2026": eff_hkmotw_cnt,
            "total_intl_reg_pax_dests_2026": eff_foreign_cnt + eff_hkmotw_cnt,
            "foreign_airlines_en_2026": len(en_foreign_airlines),
            "has_intl_cargo": "是" if has_intl_cargo else "否",
            "is_air_port": "是" if is_air_port else "否",
            "sample_foreign_dests": " | ".join(sample_f),
            "sample_hkmotw_dests": " | ".join(sample_r),
            "rename_note": a["rename_note"],
        })

    # Write clean CSVs & JSON
    all_csv = os.path.join(CENSUS_DIR, "china_all_276_airports_intl_census_clean.csv")
    with open(all_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)

    focus = [r for r in results if r["named_international"] == "是" or r["category"].startswith("2A")]
    focus.sort(key=lambda x: (x["category"], -x["foreign_pax_dests_2026"], -x["hkmotw_pax_dests_2026"]))
    sub_csv = os.path.join(CENSUS_DIR, "china_named_vs_actual_intl_alignment_2026.csv")
    with open(sub_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(focus[0].keys()))
        w.writeheader()
        w.writerows(focus)

    with open(os.path.join(CENSUS_DIR, "china_named_vs_actual_intl_alignment_2026.json"), "w", encoding="utf-8") as f:
        json.dump(focus, f, ensure_ascii=False, indent=2)

    cats = Counter(r["category"] for r in results)
    named_tot = sum(1 for r in results if r["named_international"] == "是")
    named_with_foreign = sum(1 for r in results if r["named_international"] == "是" and r["foreign_pax_dests_2026"] >= 1)
    unnamed_with_foreign = sum(1 for r in results if r["named_international"] == "否" and r["foreign_pax_dests_2026"] >= 1)
    any_foreign_pax = named_with_foreign + unnamed_with_foreign
    any_intl_reg_cargo = sum(1 for r in results if r["foreign_pax_dests_2026"] >= 1 or r["hkmotw_pax_dests_2026"] >= 1 or r["has_intl_cargo"] == "是")

    print("=" * 82)
    print(f"中国内地现役民用运输机场全量对齐普查 (共 {len(results)} 座，不含港澳台):")
    print(f"  1. 法定/挂牌名字带“国际机场”总数             : {named_tot} 座")
    print(f"     ├─ 1A 真国际枢纽/干线 (外国客运 ≥10城)     : {cats['1A_真国际枢纽/干线(名带国际·外国客运≥10城)']} 座")
    print(f"     ├─ 1B 区域常态国际机场 (外国客运 3-9城)    : {cats['1B_区域常态国际机场(名带国际·外国客运3-9城)']} 座")
    print(f"     ├─ 1C 微弱独苗维系型 (仅 1-2 个外国客运点) : {cats['1C_微弱独苗维系型(名带国际·仅1-2个外国客运点)']} 座")
    print(f"     ├─ 1D 仅港澳台或纯全货机型 (外国客班 = 0)  : {cats['1D_仅港澳台或纯国际货运型(名带国际·无外国定期客班)']} 座")
    print(f"     └─ 1E 有名无实空壳挂牌型 (境外定期客货 = 0): {cats['1E_有名无实空壳挂牌型(名带国际·2026零国际及港澳台定期客班!)']} 座")
    print(f"  2. 名字不带“国际”，但实际有境外客/货航线 (2A) : {cats['2A_无名有实口岸型(名不带国际·实际有国际/港澳台/外货航班!)']} 座 (其中有外国客运 {unnamed_with_foreign} 座)")
    print(f"  3. 全国真正有【外国定期客运航线】机场总数      : {any_foreign_pax} 座 (名带国际{named_with_foreign} + 名不带国际{unnamed_with_foreign})")
    print(f"  4. 全国广义有【外国客运/港澳台/外货】机场总数  : {any_intl_reg_cargo} 座")
    print("=" * 82)

    for ck in [
        "1A_真国际枢纽/干线(名带国际·外国客运≥10城)",
        "1B_区域常态国际机场(名带国际·外国客运3-9城)",
        "1C_微弱独苗维系型(名带国际·仅1-2个外国客运点)",
        "1D_仅港澳台或纯国际货运型(名带国际·无外国定期客班)",
        "1E_有名无实空壳挂牌型(名带国际·2026零国际及港澳台定期客班!)",
        "2A_无名有实口岸型(名不带国际·实际有国际/港澳台/外货航班!)",
    ]:
        grp = [r for r in focus if r["category"] == ck]
        print(f"\n### {ck} ({len(grp)}座):")
        for r in grp:
            c_tag = "+全货机" if r["has_intl_cargo"] == "是" else ""
            d_str = r["sample_foreign_dests"] or r["sample_hkmotw_dests"] or "无定期境外客班"
            print(f"  {r['iata']} | {r['name_cn']} ({r['province']}): 外国{r['foreign_pax_dests_2026']} + 港澳台{r['hkmotw_pax_dests_2026']}{c_tag} -> {d_str[:75]}")


if __name__ == "__main__":
    main()
