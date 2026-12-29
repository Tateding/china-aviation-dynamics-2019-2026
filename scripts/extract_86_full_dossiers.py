# -*- coding: utf-8 -*-
r"""
从已缓存的全部 276 座机场中英双语词条 (_en_pages_270.json & _zh_pages_270.json) 中，
为全部 86 座重点机场（79 座挂牌国际机场 + 7 座无名有实口岸机场）提取：
1. 100% 完整的【外国客运航点 × 承运航司】明细（不截断！）
2. 100% 完整的【港澳台地区航点 × 承运航司】明细
3. 国际全货机航点/货航摘要
4. 2025/2026 年旅客吞吐量（从英文维基 Infobox stat1_data 自动解析）
输出：data\intl_census\all_86_airports_full_dossier.json
"""

import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from execute_270_airport_intl_census import parse_active_mainland_airports, extract_zh_intl_dests
from refine_270_intl_census import (
    build_strict_overseas_And_cn_dictionaries,
    parse_en_passenger_clean,
    is_verified_foreign_dest,
)
from fetch_wiki_airline_dest_diff import is_hk_mo_tw, clean_wiki_markup

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CENSUS_DIR = os.path.join(BASE_DIR, "data", "intl_census")


def extract_zh_intl_airline_dest_pairs(ztxt):
    """Extract (airline, [dests]) from Chinese Wikipedia ===国际/港澳台航线=== section."""
    if not ztxt:
        return []
    # Find international / HMT subsection
    m = re.search(
        r"===\s*(?:國際|国际|港澳台|境外|國際及港澳台|港澳台及國際|港澳台/國際|國際/港澳台|港澳台及国际|港澳台/国际|国际/港澳台)[^=\n]*===(.*?)(?=\n==)",
        ztxt,
        re.S,
    )
    if not m:
        return []
    sec = m.group(1)
    # Remove refs & comments
    sec = re.sub(r"<ref[^>]*>.*?</ref>", "", sec, flags=re.S | re.I)
    sec = re.sub(r"<ref[^>]*/\s*>", "", sec, flags=re.I)
    sec = re.sub(r"<!--.*?-->", "", sec, flags=re.S)

    pairs = []
    # Parse {{Airport-dest-list ...}} or {{Airport destination list ...}}
    for line in sec.splitlines():
        line = line.strip()
        if not line.startswith("|") or line.startswith("|-") or line.startswith("|}"):
            continue
        # Remove template flags {{flagicon|...}} {{nowrap|...}}
        clean_l = re.sub(r"\{\{(?:flagicon|flag|CHN|PRC|HKG|MAC|TWN|MYS|SIN|LAO|PHL|THA|JPN|KOR|RUS|MGL|VNM|IDN|KHM|MMR)[^}]*\}\}", "", line, flags=re.I)
        clean_l = re.sub(r"\{\{nowrap\|([^}]+)\}\}", r"\1", clean_l, flags=re.I)
        # Protect [[A|B]] -> B
        clean_l = re.sub(r"\[\[[^\]\|]+\|([^\]]+)\]\]", r"\1", clean_l)
        clean_l = re.sub(r"\[\[([^\]]+)\]\]", r"\1", clean_l)
        clean_l = re.sub(r"<br\s*/?>", "、", clean_l, flags=re.I)
        clean_l = re.sub(r"'''[^']*'''", "", clean_l)
        parts = [p.strip() for p in clean_l.lstrip("|").split("|") if p.strip()]
        if len(parts) >= 2:
            airline = re.sub(r"（[A-Z0-9]{2}）|\([A-Z0-9]{2}\)", "", parts[0]).strip()
            dest_raw = parts[1]
            if airline and not airline.startswith("style=") and len(airline) <= 35:
                dests = [d.strip() for d in re.split(r"[、,，;；]", dest_raw) if d.strip()]
                if dests:
                    pairs.append((airline, dests))
    return pairs


def extract_infobox_pax(etxt):
    """Extract stat_year and passenger throughput from EN Wikipedia Infobox."""
    if not etxt:
        return "", ""
    my = re.search(r"\|\s*stat_year\s*=\s*(\d{4})", etxt)
    yr = my.group(1) if my else ""
    mp = re.search(r"\|\s*stat1_data\s*=\s*([0-9,]+)", etxt)
    pax = mp.group(1) if mp else ""
    return yr, pax


def main():
    airports = parse_active_mainland_airports()
    ap_by_iata = {a["iata"]: a for a in airports}
    overseas_wl, cn_bl = build_strict_overseas_And_cn_dictionaries(airports)

    en_pages = json.load(open(os.path.join(CENSUS_DIR, "_en_pages_270.json"), "r", encoding="utf-8"))
    zh_pages = json.load(open(os.path.join(CENSUS_DIR, "_zh_pages_270.json"), "r", encoding="utf-8"))
    focus_86 = json.load(open(os.path.join(CENSUS_DIR, "china_named_vs_actual_intl_alignment_2026.json"), "r", encoding="utf-8"))

    dossiers = []
    for item in focus_86:
        iata = item["iata"]
        a = ap_by_iata[iata]
        etxt = en_pages.get(a["en_wiki_title"], "")
        ztxt = zh_pages.get("呼和浩特白塔国际机场", "") if iata == "HET" else zh_pages.get(a["zh_wiki_title"], "")

        stat_yr, stat_pax = extract_infobox_pax(etxt)

        # Full EN foreign & HMT pairs (airline -> dests)
        en_pairs = parse_en_passenger_clean(etxt)
        en_foreign_map = {}
        en_hmt_map = {}
        for al, d in en_pairs:
            if is_verified_foreign_dest(d, overseas_wl, cn_bl):
                en_foreign_map.setdefault(d, set()).add(al)
            elif is_hk_mo_tw(d):
                en_hmt_map.setdefault(d, set()).add(al)

        # Full ZH international pairs
        zh_pairs = extract_zh_intl_airline_dest_pairs(ztxt)

        # Clean EHU as pure cargo
        if iata in ("EHU", "EZH"):
            en_foreign_map = {}
            en_hmt_map = {}

        dossiers.append({
            "iata": iata,
            "icao": item["icao"],
            "province": item["province"],
            "city": item["city"],
            "name_cn": item["name_cn"],
            "named_international": item["named_international"],
            "category": item["category"],
            "foreign_pax_dests_2026": item["foreign_pax_dests_2026"],
            "hkmotw_pax_dests_2026": item["hkmotw_pax_dests_2026"],
            "has_intl_cargo": item["has_intl_cargo"],
            "rename_note": item["rename_note"],
            "stat_year": stat_yr,
            "stat_pax": stat_pax,
            "en_foreign_routes": {k: sorted(v) for k, v in sorted(en_foreign_map.items())},
            "en_hmt_routes": {k: sorted(v) for k, v in sorted(en_hmt_map.items())},
            "zh_intl_routes": [{"airline": al, "dests": ds} for al, ds in zh_pairs],
        })

    out_path = os.path.join(CENSUS_DIR, "all_86_airports_full_dossier.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(dossiers, f, ensure_ascii=False, indent=2)
    print(f"Extracted full unabridged destination & airline dossiers for {len(dossiers)} airports -> {out_path}")

    # Quick coverage summary
    with_en = sum(1 for d in dossiers if d["en_foreign_routes"] or d["en_hmt_routes"])
    with_zh = sum(1 for d in dossiers if d["zh_intl_routes"])
    with_pax = sum(1 for d in dossiers if d["stat_pax"])
    print(f"Coverage: EN routes={with_en}/86 | ZH routes={with_zh}/86 | Infobox pax={with_pax}/86")


if __name__ == "__main__":
    main()
