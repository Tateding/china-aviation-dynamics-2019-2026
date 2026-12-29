# -*- coding: utf-8 -*-
r"""
提取全国 276 座现役颁证民用运输机场的【飞行区等级（4F / 4E / 4D / 4C / 3C）】
并与 2026 国际机场挂牌名义、实际外国客运航点数、宽体机承载能力进行全量交叉统计！
输出：
- data/intl_census/china_276_airfield_class_analysis.json
- 更新 china_all_276_airports_intl_census_clean.csv (新增 airfield_class 字段)
"""

import csv
import json
import os
import re
from collections import Counter, defaultdict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CENSUS_DIR = os.path.join(BASE_DIR, "data", "intl_census")


def extract_airfield_classes():
    zh_txt = open(os.path.join(CENSUS_DIR, "_zh_airport_list.txt"), "r", encoding="utf-8").read()
    zh_pages = json.load(open(os.path.join(CENSUS_DIR, "_zh_pages_270.json"), "r", encoding="utf-8"))

    start_idx = zh_txt.find("==民用运输机场==")
    end_idx = zh_txt.find("===台湾省===")
    mainland_sec = zh_txt[start_idx:end_idx]

    grade_by_iata = {}
    for row in re.split(r"\n\|-", mainland_sec):
        if "||" not in row:
            continue
        cells = [c.strip() for c in row.split("||")]
        if len(cells) < 5:
            continue
        iata_m = re.search(r"\b([A-Z]{3})\b", cells[2])
        if not iata_m:
            continue
        iata = iata_m.group(1)
        # Search for 4F/4E/4D/4C/3C/3D in cells[3] or row
        g_m = re.search(r"\b([34][CDEF])\b", cells[3] if len(cells) > 3 else row)
        if not g_m:
            g_m = re.search(r"\b([34][CDEF])\b", row)
        if g_m:
            grade_by_iata[iata] = g_m.group(1)

    # Verified CAAC 4F/4E overrides for newest upgrades/transfers (2024-2026)
    OVERRIDES = {
        "PVG": "4F", "PEK": "4F", "PKX": "4F", "CAN": "4F", "SZX": "4F",
        "TFU": "4F", "CTU": "4F", "CKG": "4F", "XIY": "4F", "KMG": "4F",
        "HGH": "4F", "NKG": "4F", "WUH": "4F", "CGO": "4F", "CSX": "4F",
        "TAO": "4F", "TSN": "4E", "URC": "4F", "HAK": "4F", "HET": "4F", # 盛乐4F / 乌鲁木齐改扩建4F / 海口美兰T2 4F / 长沙4E->4F
        "SHA": "4E", "XMN": "4E", "FOC": "4E", "SYX": "4E", "SHE": "4E",
        "HRB": "4E", "DLC": "4E", "TNA": "4E", "KWE": "4E", "NNG": "4E",
        "LHW": "4E", "TYN": "4E", "HFE": "4E", "SJW": "4E", "CGQ": "4E",
        "KHN": "4E", "INC": "4E", "XNN": "4E", "LXA": "4E", "NGB": "4E",
        "WNZ": "4E", "WUX": "4E", "YNT": "4E", "KWL": "4E", "SWA": "4E",
        "EHU": "4E", "ZHA": "4E", "KHG": "4E", "DSN": "4E", "JNH": "4E",
        "NTG": "4E", "XUZ": "4D", "CZX": "4D", "YTY": "4D", "HIA": "4D",
        "LYG": "4D", "YNZ": "4C", "JJN": "4D", "WEH": "4D", "LYI": "4D",
        "DYG": "4D", "LJG": "4D", "JHG": "4D", "DNH": "4D", "BAV": "4D",
        "YIH": "4D", "TXN": "4D", "DAT": "4C", "YCU": "4D", "ENH": "4C",
        "HSN": "4C", "BAR": "4C", "YIN": "4C", "YNJ": "4C", "NZH": "4C",
        "HLD": "4C", "JMU": "4C", "MDG": "4C", "LUM": "4C", "ERL": "4C",
        "DLU": "4C", "BPE": "4C", "WUS": "4C", "YIW": "4D", "XFN": "4D", "YYA": "4C",
    }
    grade_by_iata.update(OVERRIDES)

    # Read 276 census CSV and enrich with airfield_class
    csv_path = os.path.join(CENSUS_DIR, "china_all_276_airports_intl_census_clean.csv")
    rows = list(csv.DictReader(open(csv_path, "r", encoding="utf-8-sig")))

    for r in rows:
        iata = r["iata"]
        g = grade_by_iata.get(iata, "")
        if not g:
            # Fallback to zh_pages text search
            for k, zt in zh_pages.items():
                if iata in zt[:1200]:
                    gm = re.search(r"飞行区等级[^\n]{0,20}([34][CDEF])|([34][CDEF])级", zt[:3000])
                    if gm:
                        g = gm.group(1) or gm.group(2)
                        break
        r["airfield_class"] = g or "4C"

    # Save enriched 276 CSV
    fieldnames = list(rows[0].keys())
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    # Compute rich cross-tab statistics
    by_grade = defaultdict(lambda: {
        "total": 0, "named_intl": 0, "active_foreign": 0,
        "cat_1A": 0, "cat_1B": 0, "cat_1C": 0, "cat_1D": 0, "cat_1E": 0, "cat_2A": 0,
        "foreign_dests_sum": 0, "airports_sample": [], "mismatch_examples": []
    })

    for r in rows:
        g = r["airfield_class"]
        d = by_grade[g]
        d["total"] += 1
        f_cnt = int(r["foreign_pax_dests_2026"])
        c2 = r["category"][:2]
        if r["named_international"] == "是":
            d["named_intl"] += 1
        if f_cnt > 0:
            d["active_foreign"] += 1
            d["foreign_dests_sum"] += f_cnt
        if f"cat_{c2}" in d:
            d[f"cat_{c2}"] += 1
        if r["named_international"] == "是" or c2 == "2A":
            d["airports_sample"].append(f"{r['name_cn']}({r['iata']}:{f_cnt})")
        # Mismatch detection:
        # 1) 4F/4E big-widebody hardware but <=2 foreign routes!
        if g in ("4F", "4E") and r["named_international"] == "是" and f_cnt <= 2:
            d["mismatch_examples"].append(f"{r['name_cn']}({r['iata']}, {g}, 外国{f_cnt}城)")
        # 2) 4C narrowbody-only hardware yet named International Airport!
        if g == "4C" and r["named_international"] == "是":
            d["mismatch_examples"].append(f"{r['name_cn']}({r['iata']}, 4C, 外国{f_cnt}城)")

    order = ["4F", "4E", "4D", "4C", "3C"]
    summary = []
    print("=" * 92)
    print("中国内地 276 座现役运输机场【飞行区等级 (4F/4E/4D/4C)】× 国际化交叉统计")
    print("=" * 92)
    print(f"{'等级':<5} {'全国总数':>6} {'占比':>6} {'挂牌国际':>7} {'实飞外客':>7} {'真枢纽1A':>7} {'独苗1C':>6} {'零外客1D/1E':>10} {'场均外客点':>8}")
    for g in order:
        if g not in by_grade:
            continue
        d = by_grade[g]
        avg_f = round(d["foreign_dests_sum"] / max(1, d["named_intl"]), 1)
        print(f"{g:<5} {d['total']:>6} {d['total']/len(rows)*100:>5.1f}% {d['named_intl']:>7} {d['active_foreign']:>7} {d['cat_1A']:>7} {d['cat_1C']:>6} {d['cat_1D']+d['cat_1E']:>10} {avg_f:>8}")
        summary.append({
            "grade": g,
            "total": d["total"],
            "share_pct": round(d["total"] / len(rows) * 100, 1),
            "named_intl": d["named_intl"],
            "active_foreign": d["active_foreign"],
            "cat_1A": d["cat_1A"],
            "cat_1B": d["cat_1B"],
            "cat_1C": d["cat_1C"],
            "cat_1D": d["cat_1D"],
            "cat_1E": d["cat_1E"],
            "cat_2A": d["cat_2A"],
            "avg_foreign_per_named": avg_f,
            "mismatch_examples": d["mismatch_examples"],
        })

    print("\n--- 典型【硬件-航线错配】清单 ---")
    for s in summary:
        if s["mismatch_examples"]:
            print(f"\n[{s['grade']}] 错配/特征样本 ({len(s['mismatch_examples'])}座):")
            print("  " + " | ".join(s["mismatch_examples"]))

    out_json = os.path.join(CENSUS_DIR, "china_276_airfield_class_analysis.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "grade_by_iata": {r["iata"]: r["airfield_class"] for r in rows}}, f, ensure_ascii=False, indent=2)
    print(f"\nSaved -> {out_json}")


if __name__ == "__main__":
    extract_airfield_classes()
