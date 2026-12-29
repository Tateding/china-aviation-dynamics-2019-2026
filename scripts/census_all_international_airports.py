# -*- coding: utf-8 -*-
"""
全量普查：中国内地(不含港澳台)所有“名字带‘国际机场’” vs “名字不带‘国际’但有口岸/国际线”的运输机场
双源交叉核验：
1. 中文维基百科《中华人民共和国机场列表》+ 民航局2023-2026最新更名批复 + 各机场中文词条2026航点表
2. 英文维基百科《List of airports in China》+ OurAirports (319座境内IATA机场) + 各机场英文词条2026 Airlines and destinations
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
DATA_DIR = os.path.join(BASE_DIR, "data")
CENSUS_DIR = os.path.join(DATA_DIR, "intl_census")
os.makedirs(CENSUS_DIR, exist_ok=True)

CTX = ssl._create_unverified_context()
UA = {
    "User-Agent": "ChinaAirportStudy/1.0 (https://github.com/china-aviation-study/airport; research@example.org) Python-urllib/3.13"
}


def api_get(host, params):
    qs = urllib.parse.urlencode(params)
    url = f"https://{host}/w/api.php?{qs}"
    req = urllib.request.Request(url, headers=UA)
    raw = urllib.request.urlopen(req, timeout=25, context=CTX).read().decode("utf-8")
    return json.loads(raw)


def fetch_master_lists():
    zh_cache = os.path.join(CENSUS_DIR, "_zh_airport_list.txt")
    en_cache = os.path.join(CENSUS_DIR, "_en_airport_list.txt")

    if not os.path.exists(zh_cache):
        d = api_get("zh.wikipedia.org", {
            "action": "query",
            "prop": "revisions",
            "titles": "中华人民共和国机场列表",
            "rvprop": "content",
            "rvslots": "main",
            "format": "json",
        })
        txt = next(iter(d["query"]["pages"].values()))["revisions"][0]["slots"]["main"]["*"]
        open(zh_cache, "w", encoding="utf-8").write(txt)
    else:
        txt = open(zh_cache, "r", encoding="utf-8").read()

    if not os.path.exists(en_cache):
        d = api_get("en.wikipedia.org", {
            "action": "query",
            "prop": "revisions",
            "titles": "List_of_airports_in_China",
            "rvprop": "content",
            "rvslots": "main",
            "format": "json",
        })
        etxt = next(iter(d["query"]["pages"].values()))["revisions"][0]["slots"]["main"]["*"]
        open(en_cache, "w", encoding="utf-8").write(etxt)
    else:
        etxt = open(en_cache, "r", encoding="utf-8").read()

    return txt, etxt


def inspect_lists():
    zh_txt, en_txt = fetch_master_lists()

    # Extract all [[...机场...]] links paired with 3-letter IATA codes in zh_txt
    # Stop before closed/planned sections if separated, or inspect row structure
    lines = zh_txt.splitlines()
    zh_matches = []
    current_prov = ""
    for line in lines:
        m_sec = re.match(r"^===?\s*([^=]+?)\s*===?$", line)
        if m_sec:
            current_prov = re.sub(r"\[\[|\]\]", "", m_sec.group(1)).strip()
        # Look for IATA (3 uppercase) + ICAO (Zxxx) + [[...机场...]]
        m_ap = re.search(r"\[\[([^\]\|]+机场)(?:\|([^\]]+))?\]\]", line)
        m_iata = re.findall(r"\b([A-Z]{3})\b", line)
        m_icao = re.findall(r"\b(Z[A-Z]{3})\b", line)
        if m_ap and (m_iata or m_icao):
            title_zh = m_ap.group(1).strip()
            disp_zh = (m_ap.group(2) or title_zh).strip()
            # Filter out non-IATA 3-letter tokens like VOR/ILS/4E
            iatas = [c for c in m_iata if c not in ("TBA", "TBD", "N/A", "VIP", "CAAC")]
            iata = iatas[0] if iatas else ""
            icao = m_icao[0] if m_icao else ""
            zh_matches.append((current_prov, iata, icao, title_zh, disp_zh, line[:120]))

    print(f"Found {len(zh_matches)} airport rows in ZH list")
    intl_zh = [x for x in zh_matches if "国际机场" in x[3] or "国际机场" in x[4]]
    print(f"Rows containing '国际机场' in ZH list: {len(intl_zh)}")
    for x in intl_zh[:30]:
        print(" ", x[:5])

    # Also extract EN [[...Airport...]] + IATA from en_txt
    en_by_iata = {}
    for row in re.split(r"\n\|-", en_txt):
        m_iata = re.search(r"\|\s*([A-Z]{3})\s*\|\|\s*(Z[A-Z]{3})", row)
        if not m_iata:
            # Try alternative column order
            iatas = re.findall(r"\|\s*([A-Z]{3})\s*(?:\|\||\n)", row)
            icaos = re.findall(r"\b(Z[A-Z]{3})\b", row)
            iata = iatas[0] if iatas else ""
            icao = icaos[0] if icaos else ""
        else:
            iata, icao = m_iata.group(1), m_iata.group(2)
        m_link = re.search(r"\[\[([^\]\|]+Airport[^\]\|]*)(?:\|([^\]]+))?\]\]", row, re.I)
        if iata and m_link:
            en_by_iata[iata] = m_link.group(1).strip()

    print(f"Extracted {len(en_by_iata)} IATA -> EN Wiki Title mappings")


if __name__ == "__main__":
    inspect_lists()
