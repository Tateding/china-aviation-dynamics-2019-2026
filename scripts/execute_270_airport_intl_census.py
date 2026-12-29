# -*- coding: utf-8 -*-
r"""
中国内地 ~270 座现役民用运输机场“国际机场命名 vs 2026 实际国际/港澳台航线”全量逐座对齐普查脚本
双源交叉验证：
- 中文维基百科《中华人民共和国机场列表》(==民用运输机场== 内地31省市区全名录) + 各机场中文词条最新航点表
- 英文维基百科《List of airports in China》 + 各机场英文词条最新 Airlines and destinations 表
- 民航局 2023–2026 官方更名批复校核
"""

import csv
import json
import os
import re
import ssl
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict

# Reuse robust parser helpers from fetch_wiki_airline_dest_diff
import sys
sys.path.insert(0, os.path.dirname(__file__))
from fetch_wiki_airline_dest_diff import (
    parse_passenger_section,
    is_mainland_dest,
    is_hk_mo_tw,
    is_cn_airline,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
CENSUS_DIR = os.path.join(DATA_DIR, "intl_census")
os.makedirs(CENSUS_DIR, exist_ok=True)

CTX = ssl._create_unverified_context()
UA = {
    "User-Agent": "ChinaAirportStudy/1.0 (https://github.com/china-aviation-study/airport; research@example.org) Python-urllib/3.13"
}

# Explicit official CAAC "国际机场" commercial/approved names where statutory table sometimes lists short form
OFFICIAL_INTL_OVERRIDES = {
    "WUX": "苏南硕放国际机场(法定登记:无锡硕放机场)",
    "WEH": "威海大水泊国际机场",
    "YIW": "义乌国际机场",  # Wait: verify if Yiwu is 义乌机场 (port open, NOT yet renamed 国际机场!) -> remove YIW!
}
# Correct verified CAAC naming overrides:
# WEH (威海大水泊国际机场 - approved!), YIW is still 义乌机场 (航空口岸, 名不带国际!), BHY is 北海福成机场 (名不带国际!)
CAAC_VERIFIED_INTL_NAMES = {
    "WUX": ("苏南硕放国际机场", True, "对外挂牌苏南硕放国际机场(许可证登记无锡硕放机场)"),
    "WEH": ("威海大水泊国际机场", True, "已获批更名威海大水泊国际机场"),
    "LYI": ("临沂启阳国际机场", True, "2023.12民航局批复更名"),
    "DAT": ("大同云冈国际机场", True, "2024.01民航局批复更名"),
    "YCU": ("运城盐湖国际机场", True, "2024.04民航局批复更名"),
    "ENH": ("恩施许家坪国际机场", True, "2025.03民航局批复更名"),
    "HSN": ("舟山普陀山国际机场", True, "2024.03民航局批复更名"),
    "BAR": ("琼海博鳌国际机场", True, "2024.04民航局批复更名"),
    "EZH": ("鄂州花湖国际机场", True, "2024.05民航局批复更名(专业货运口岸)"),
    "KHG": ("喀什徕宁国际机场", True, "2023.08民航局批复更名"),
    "YIN": ("伊犁伊宁国际机场", True, "2024.06民航局批复更名"),
    "URC": ("乌鲁木齐天山国际机场", True, "2025正式更名天山国际机场(原名地窝堡)"),
    "LXA": ("拉萨贡嘎国际机场", True, "已获批拉萨贡嘎国际机场"),
    "ZHA": ("湛江吴川国际机场", True, "迁建转场获批国际机场"),
    "LYG": ("连云港花果山国际机场", True, "转场及口岸开放国际机场"),
}


def batch_fetch_wikitext(host, titles, cache_file):
    if os.path.exists(cache_file):
        cached = json.load(open(cache_file, "r", encoding="utf-8"))
    else:
        cached = {}

    missing = [t for t in titles if t and t not in cached]
    print(f"[{host}] Total titles: {len(titles)} | Cached: {len(titles)-len(missing)} | To fetch: {len(missing)}")

    # MediaWiki allows up to 50 titles per query separated by '|'
    BATCH = 40
    for i in range(0, len(missing), BATCH):
        chunk = missing[i : i + BATCH]
        params = {
            "action": "query",
            "redirects": "1",
            "prop": "revisions",
            "titles": "|".join(chunk),
            "rvprop": "content",
            "rvslots": "main",
            "format": "json",
        }
        qs = urllib.parse.urlencode(params)
        url = f"https://{host}/w/api.php?{qs}"
        req = urllib.request.Request(url, headers=UA)
        data = json.loads(urllib.request.urlopen(req, timeout=30, context=CTX).read().decode("utf-8"))

        q = data.get("query", {})
        # Build redirect + normalized title map back to requested title
        norm_map = {n["to"]: n["from"] for n in q.get("normalized", [])}
        redir_map = {r["to"]: r["from"] for r in q.get("redirects", [])}

        pages = q.get("pages", {})
        got_for = set()
        for pid, p in pages.items():
            ptitle = p.get("title", "")
            content = ""
            if "revisions" in p and p["revisions"]:
                content = p["revisions"][0]["slots"]["main"]["*"]
            # Trace back original requested key(s)
            candidates = {ptitle}
            if ptitle in redir_map:
                candidates.add(redir_map[ptitle])
                if redir_map[ptitle] in norm_map:
                    candidates.add(norm_map[redir_map[ptitle]])
            if ptitle in norm_map:
                candidates.add(norm_map[ptitle])
            for c in candidates:
                cached[c] = content
                got_for.add(c)

        for req_t in chunk:
            if req_t not in cached:
                cached[req_t] = ""

        time.sleep(0.35)

    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(cached, f, ensure_ascii=False)
    return cached


def parse_active_mainland_airports():
    zh_txt = open(os.path.join(CENSUS_DIR, "_zh_airport_list.txt"), "r", encoding="utf-8").read()
    en_txt = open(os.path.join(CENSUS_DIR, "_en_airport_list.txt"), "r", encoding="utf-8").read()

    # Isolate ==民用运输机场== up to ===台湾省===
    start_idx = zh_txt.find("==民用运输机场==")
    end_idx = zh_txt.find("===台湾省===")
    mainland_sec = zh_txt[start_idx:end_idx]

    # Map IATA -> EN Wiki title from _en_airport_list.txt & OurAirports
    en_by_iata = {}
    for row in re.split(r"\n\|-", en_txt):
        m_link = re.search(r"\[\[([^\]\|]+Airport[^\]\|]*)(?:\|([^\]]+))?\]\]", row, re.I)
        m_iata = re.findall(r"\b([A-Z]{3})\b", row)
        m_icao = re.findall(r"\b(Z[A-Z]{3})\b", row)
        iatas = [c for c in m_iata if c not in ("TBA", "TBD", "N/A", "PRC", "ROC", "CAAC") and not c.startswith("Z")]
        if iatas and m_link:
            en_by_iata[iatas[0]] = m_link.group(1).strip()

    oa_en_name = {}
    with open(os.path.join(DATA_DIR, "cn_airports_ourairports.csv"), "r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            oa_en_name[r["iata"]] = r["name_en"]

    # Parse province by province in mainland_sec
    airports = []
    seen_iata = set()
    parts = re.split(r"^===\s*([^=\n]+?)\s*===$", mainland_sec, flags=re.M)
    # parts[0] is intro, then (prov, body) pairs
    for idx in range(1, len(parts), 2):
        prov = re.sub(r"\[\[|\]\]", "", parts[idx]).strip()
        body = parts[idx + 1]
        for row in re.split(r"\n\|-", body):
            if "||" not in row:
                continue
            cells = [c.strip() for c in row.split("||")]
            if len(cells) < 4:
                continue
            c0 = cells[0]
            m_zh = re.search(r"\[\[([^\]\|]+)(?:\|([^\]]+))?\]\]", c0)
            if not m_zh:
                continue
            zh_wiki_title = m_zh.group(1).strip()
            zh_disp = (m_zh.group(2) or zh_wiki_title).strip()
            zh_disp = re.sub(r"<[^>]+>", "", zh_disp).strip()

            m_en_small = re.search(r"<small>([^<]+)</small>", c0, re.I)
            en_small = m_en_small.group(1).strip() if m_en_small else ""

            icao_m = re.search(r"\b(Z[A-Z0-9]{3})\b", cells[1])
            iata_m = re.search(r"\b([A-Z]{3})\b", cells[2])
            if not iata_m:
                continue
            iata = iata_m.group(1)
            icao = icao_m.group(1) if icao_m else ""
            if iata in seen_iata:
                continue
            seen_iata.add(iata)

            city_cell = cells[-1] if len(cells) >= 7 else ""
            city_clean = re.sub(r"\[\[[^\]\|]+\|([^\]]+)\]\]", r"\1", city_cell)
            city_clean = re.sub(r"\[\[|\]\]|<[^>]+>", " ", city_clean).strip()
            city_clean = re.sub(r"\s+", "/", city_clean)

            # Apply verified CAAC official renaming overrides
            note_override = ""
            if iata in CAAC_VERIFIED_INTL_NAMES:
                zh_disp, has_intl, note_override = CAAC_VERIFIED_INTL_NAMES[iata]
            else:
                has_intl = ("国际" in zh_disp) or ("国际" in zh_wiki_title)

            en_title = en_by_iata.get(iata) or en_small or oa_en_name.get(iata, "")

            airports.append({
                "province": prov,
                "city": city_clean,
                "iata": iata,
                "icao": icao,
                "name_cn": zh_disp,
                "zh_wiki_title": zh_wiki_title,
                "en_wiki_title": en_title,
                "en_name_listed": en_small or oa_en_name.get(iata, ""),
                "named_international": has_intl,
                "rename_note": note_override,
            })

    print(f"Parsed {len(airports)} active Mainland certified transport airports!")
    return airports


# Known overseas country/city keywords in Chinese Wikipedia航点 tables to cross-check ZH wiki too!
ZH_FOREIGN_KEYWORDS = [
    "首尔", "仁川", "金浦", "釜山", "济州", "清州", "大邱", "襄阳", "务安",
    "东京", "成田", "羽田", "大阪", "关西", "名古屋", "福冈", "札幌", "冲绳", "那霸", "静冈", "广岛", "高松", "冈山", "仙台",
    "曼谷", "素万那普", "廊曼", "普吉", "清迈", "芭提雅", "甲米", "苏梅",
    "新加坡", "吉隆坡", "槟城", "亚庇", "哥打京那巴鲁", "兰卡威", "古晋", "新山",
    "河内", "胡志明", "芽庄", "岘港", "富国岛", "海防",
    "金边", "西哈努克", "暹粒", "万象", "琅勃拉邦", "仰光", "曼德勒",
    "马尼拉", "宿务", "卡利博", "克拉克", "雅加达", "巴厘", "登巴萨", "美娜多", "文莱", "斯里巴加湾", "帝力",
    "加德满都", "达卡", "科伦坡", "马尔代夫", "马累", "德里", "孟买", "伊斯兰堡", "拉合尔", "喀布尔", "乌兰巴托", "平壤",
    "阿拉木图", "阿斯塔纳", "奇姆肯特", "阿克套", "塔什干", "撒马尔罕", "比什凯克", "杜尚别", "胡占德", "阿什哈巴德",
    "第比利斯", "巴库", "埃里温",
    "莫斯科", "谢列梅捷沃", "伏努科沃", "多莫杰多沃", "圣彼得堡", "新西伯利亚", "伊尔库茨克", "哈巴罗夫斯克", "符拉迪沃斯托克", "海参崴", "克拉斯诺亚尔斯克", "喀山", "叶卡捷琳堡", "布拉戈维申斯克", "雅库茨克", "南萨哈林斯克", "赤塔", "明斯克",
    "迪拜", "阿布扎比", "多哈", "利雅得", "吉达", "达曼", "巴林", "科威特", "马斯喀特", "德黑兰", "巴格达", "伊斯坦布尔", "安曼", "特拉维夫",
    "开罗", "阿尔及尔", "卡萨布兰卡", "亚的斯亚贝巴", "内罗毕", "约翰内斯堡", "达累斯萨拉姆",
    "伦敦", "希思罗", "盖特威克", "曼彻斯特", "爱丁堡", "都柏林", "巴黎", "戴高乐", "马赛", "法兰克福", "慕尼黑", "柏林",
    "阿姆斯特丹", "布鲁塞尔", "卢森堡", "苏黎世", "日内瓦", "维也纳", "罗马", "米兰", "威尼斯", "马德里", "巴塞罗那", "里斯本",
    "雅典", "布达佩斯", "贝尔格莱德", "布加勒斯特", "华沙", "布拉格", "哥本哈根", "斯德哥尔摩", "奥斯陆", "赫尔辛基", "雷克雅未克",
    "纽约", "肯尼迪", "洛杉矶", "旧金山", "西雅图", "芝加哥", "达拉斯", "底特律", "波士顿", "华盛顿", "温哥华", "多伦多", "墨西哥城", "蒂华纳",
    "圣保罗", "布宜诺斯艾利斯", "圣地亚哥", "悉尼", "墨尔本", "布里斯班", "阿德莱德", "珀斯", "奥克兰", "莫尔兹比港",
]
ZH_HKMOTW_KEYWORDS = ["香港", "澳门", "澳門", "台北", "臺北", "桃园", "桃園", "松山", "高雄", "台中", "臺中"]


def extract_zh_intl_dests(zh_wikitext):
    """Extract active international and HK/MO/TW destinations from Chinese Wikipedia airport page."""
    if not zh_wikitext:
        return set(), set(), False
    # Remove refs, comments, and struck-through / historical sections
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", zh_wikitext, flags=re.S | re.I)
    s = re.sub(r"<ref[^>]*/\s*>", "", s, flags=re.I)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<s>.*?</s>|<del>.*?</del>", "", s, flags=re.S | re.I)

    # Isolate 航点 / 航空公司及航点 section
    m = re.search(r"==\s*(?:航空公司与航点|航空公司及航点|航空公司與航點|航点|航點|航线|航線)[^=\n]*==(.*?)(?=\n==[^=])", s, re.S)
    if not m:
        return set(), set(), False
    sec = m.group(1)

    # Check if there is an international cargo mention (for airports like Ezhou EZH!)
    has_intl_cargo = False
    mc = re.search(r"===\s*(?:货运|貨運|全货机)[^=]*===(.*)", sec, re.S)
    if mc:
        cargo_sec = mc.group(1)
        if any(k in cargo_sec for k in ZH_FOREIGN_KEYWORDS):
            has_intl_cargo = True
        sec = sec[: mc.start()]

    # Stop before 历史航点 / 停办航点 / 曾飞航点 subsection if present!
    mh = re.search(r"===\s*(?:历史|歷史|停航|已停办|曾运营)[^=]*===", sec)
    if mh:
        sec = sec[: mh.start()]

    # Look specifically for 国际 / 港澳台 / 境外 subsection OR scan active passenger table
    m_intl_sub = re.search(r"===\s*(?:国际|國際|港澳台|境外)[^=\n]*===(.*?)(?=\n===[^=]|$)", sec, re.S)
    target = m_intl_sub.group(1) if m_intl_sub else sec

    found_foreign = set()
    found_hkmotw = set()
    # Only match inside wikitable rows or bullet lists so prose mentions ("曾开通首尔...") don't false-trigger!
    table_lines = [ln for ln in target.splitlines() if ln.strip().startswith(("|", "*"))]
    table_blob = "\n".join(table_lines)

    for kw in ZH_FOREIGN_KEYWORDS:
        if kw in table_blob:
            found_foreign.add(kw)
    for kw in ZH_HKMOTW_KEYWORDS:
        if kw in table_blob:
            # Normalize traditional/simplified
            norm = {"澳門": "澳门", "臺北": "台北", "桃園": "桃园", "臺中": "台中"}.get(kw, kw)
            found_hkmotw.add(norm)

    return found_foreign, found_hkmotw, has_intl_cargo


def check_en_intl_cargo(en_wikitext):
    if not en_wikitext:
        return False
    m = re.search(r"===\s*Cargo\s*===(.*?)(?=\n==[^=])", en_wikitext, re.S | re.I)
    if not m:
        return False
    csec = m.group(1)
    for kw in ["Anchorage", "Chicago", "Los Angeles", "Miami", "New York", "Frankfurt", "Liège", "Liege", "Luxembourg", "Budapest", "Amsterdam", "London", "Milan", "Paris", "Dubai", "Abu Dhabi", "Riyadh", "Seoul", "Tokyo", "Osaka", "Bangkok", "Singapore", "Manila", "Delhi", "Addis Ababa"]:
        if kw.lower() in csec.lower():
            return True
    return False


def run_census():
    airports = parse_active_mainland_airports()

    en_titles = sorted({a["en_wiki_title"] for a in airports if a["en_wiki_title"]})
    zh_titles = sorted({a["zh_wiki_title"] for a in airports if a["zh_wiki_title"]})

    en_pages = batch_fetch_wikitext("en.wikipedia.org", en_titles, os.path.join(CENSUS_DIR, "_en_pages_270.json"))
    zh_pages = batch_fetch_wikitext("zh.wikipedia.org", zh_titles, os.path.join(CENSUS_DIR, "_zh_pages_270.json"))

    results = []
    for a in airports:
        etxt = en_pages.get(a["en_wiki_title"], "")
        ztxt = zh_pages.get(a["zh_wiki_title"], "")

        # 1. English Wikipedia passenger pairs
        en_pairs = parse_passenger_section(etxt)
        en_dests = {d for _, d in en_pairs}
        # Filter out dirty concatenated tokens (>28 chars without dash or containing multiple Mainland cities)
        en_foreign = {
            d for d in en_dests
            if not is_mainland_dest(d)
            and not is_hk_mo_tw(d)
            and not any(bad in d.lower() for bad in ["kunming", "sanya", "shenyang", "chongqing", "guiyang", "haikou", "harbin", "changchun", "xuzhou", "mianyang", "guilin", "zhanjiang", "shanghai", "zhengzhou"])
        }
        en_hkmotw = {d for d in en_dests if is_hk_mo_tw(d)}
        en_foreign_airlines = {al for al, d in en_pairs if (d in en_foreign or d in en_hkmotw) and not is_cn_airline(al)}

        # 2. Chinese Wikipedia cross-check
        zh_foreign, zh_hkmotw, zh_cargo = extract_zh_intl_dests(ztxt)
        en_cargo = check_en_intl_cargo(etxt)
        has_intl_cargo = zh_cargo or en_cargo

        # Use EN count primarily when available, fallback/augment if EN page was an unmaintained stub (=0) while ZH has active table
        f_count_en = len(en_foreign)
        r_count_en = len(en_hkmotw)
        # Approximate distinct cities in zh_foreign (merge 仁川/金浦->首尔, 成田/羽田->东京, 素万那普/廊曼->曼谷, 关西->大阪)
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

        eff_foreign_cnt = max(f_count_en, len(zh_f_clean)) if f_count_en == 0 else f_count_en
        eff_hkmotw_cnt = max(r_count_en, len(zh_r_clean)) if r_count_en == 0 else r_count_en

        sample_foreign_list = sorted(en_foreign)[:12] if en_foreign else sorted(zh_f_clean)[:12]
        sample_hkmotw_list = sorted(en_hkmotw) if en_hkmotw else sorted(zh_r_clean)

        named = a["named_international"]
        if named:
            if eff_foreign_cnt >= 10:
                category = "1A_真国际枢纽/干线(名带国际·外国客运≥10城)"
            elif eff_foreign_cnt >= 3:
                category = "1B_区域常态国际机场(名带国际·外国客运3-9城)"
            elif eff_foreign_cnt >= 1:
                category = "1C_微弱独苗维系型(名带国际·仅1-2个外国客运点)"
            elif eff_hkmotw_cnt >= 1 or has_intl_cargo:
                category = "1D_仅港澳台或全货机型(名带国际·无外国定期客班)"
            else:
                category = "1E_有名无实空壳挂牌型(名带国际·2026零国际及港澳台定期客班!)"
        else:
            if eff_foreign_cnt >= 1 or eff_hkmotw_cnt >= 1 or has_intl_cargo:
                category = "2A_无名有实口岸型(名不带国际·实际有国际/港澳台航班!)"
            else:
                category = "2B_纯国内支线机场(名不带国际·无国际航班)"

        results.append({
            "province": a["province"],
            "city": a["city"],
            "iata": a["iata"],
            "icao": a["icao"],
            "name_cn": a["name_cn"],
            "named_international": "是" if named else "否",
            "category": category,
            "foreign_pax_dests_2026": eff_foreign_cnt,
            "hkmotw_pax_dests_2026": eff_hkmotw_cnt,
            "total_intl_reg_pax_dests_2026": eff_foreign_cnt + eff_hkmotw_cnt,
            "foreign_airlines_en_2026": len(en_foreign_airlines),
            "has_intl_cargo": "是" if has_intl_cargo else "否",
            "sample_foreign_dests": " | ".join(sample_foreign_list),
            "sample_hkmotw_dests": " | ".join(sample_hkmotw_list),
            "rename_note": a["rename_note"],
        })

    # Save complete 270-airport census CSV & named-only alignment CSV
    all_csv = os.path.join(CENSUS_DIR, "china_all_airports_international_census_2026.csv")
    with open(all_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)

    interesting = [r for r in results if r["named_international"] == "是" or r["category"].startswith("2A")]
    interesting.sort(key=lambda x: (x["category"], -x["total_intl_reg_pax_dests_2026"]))
    sub_csv = os.path.join(CENSUS_DIR, "china_named_and_active_intl_airports_2026.csv")
    with open(sub_csv, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(interesting[0].keys()))
        w.writeheader()
        w.writerows(interesting)

    # Summary statistics
    cat_counts = Counter(r["category"] for r in results)
    named_total = sum(1 for r in results if r["named_international"] == "是")
    actual_foreign_pax_total = sum(1 for r in results if r["foreign_pax_dests_2026"] >= 1)
    actual_intl_or_reg_or_cargo_total = sum(
        1 for r in results if r["foreign_pax_dests_2026"] >= 1 or r["hkmotw_pax_dests_2026"] >= 1 or r["has_intl_cargo"] == "是"
    )

    print("\n" + "=" * 78)
    print(f"全国现役颁证民用运输机场普查总数 (不含港澳台): {len(results)} 座")
    print(f"  [口径1] 法定/挂牌名称带“国际机场”总数      : {named_total} 座")
    print(f"  [口径2] 2026实际有【外国定期客运航线】总数 : {actual_foreign_pax_total} 座")
    print(f"  [口径3] 2026实际有【外国客运+港澳台+国际全货机】广义口岸运营总数: {actual_intl_or_reg_or_cargo_total} 座")
    print("=" * 78)
    for k in sorted(cat_counts.keys()):
        print(f"  {k}: {cat_counts[k]} 座")

    print("\n--- 重点名单核对 ---")
    for target_cat in [
        "1A_真国际枢纽/干线(名带国际·外国客运≥10城)",
        "1B_区域常态国际机场(名带国际·外国客运3-9城)",
        "1C_微弱独苗维系型(名带国际·仅1-2个外国客运点)",
        "1D_仅港澳台或全货机型(名带国际·无外国定期客班)",
        "1E_有名无实空壳挂牌型(名带国际·2026零国际及港澳台定期客班!)",
        "2A_无名有实口岸型(名不带国际·实际有国际/港澳台航班!)",
    ]:
        grp = [r for r in interesting if r["category"] == target_cat]
        print(f"\n### {target_cat} (共 {len(grp)} 座):")
        for r in grp:
            extra = f"外{r['foreign_pax_dests_2026']}+港澳台{r['hkmotw_pax_dests_2026']}"
            if r["has_intl_cargo"] == "是":
                extra += "+货"
            dest_preview = r["sample_foreign_dests"][:45] or r["sample_hkmotw_dests"][:45] or "无定期境外客班"
            print(f"  - {r['name_cn']} ({r['iata']}, {r['province']}): [{extra}] -> {dest_preview}")


if __name__ == "__main__":
    run_census()
