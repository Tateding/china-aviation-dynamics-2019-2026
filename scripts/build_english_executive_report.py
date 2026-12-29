# -*- coding: utf-8 -*-
r"""
Generate standalone English Executive Summary Report:
`report/China_Aviation_2019_vs_2026_Executive_Report_EN.html`
Zero external dependencies (key figures embedded as Base64), matching the bilingual GitHub release.
"""

import base64
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
FIG_DIR = os.path.join(BASE_DIR, "report", "figures")
OUT_HTML = os.path.join(BASE_DIR, "report", "China_Aviation_2019_vs_2026_Executive_Report_EN.html")

sys.path.insert(0, os.path.join(BASE_DIR, "scripts"))
from build_i18n_en import GLOBAL_HUB_EN, COUNTRY_EN

REGION_EN = {
    "中国内地": "Mainland China", "欧洲": "Europe", "欧洲/欧亚": "Europe / Eurasia",
    "中东": "Middle East", "亚太": "Asia-Pacific", "港澳台": "Hong Kong SAR", "北美": "North America",
}

GRADE_EN_DESC = {
    "4F": "Super-jumbos (A380 / B747-8F) — highest ICAO civil rating",
    "4E": "Modern long-haul widebodies (B777 / B787 / A350 / A330)",
    "4D": "Legacy mid-size aircraft (B757 / B767); cannot fit modern widebodies",
    "4C": "Single-aisle narrowbodies only (B737 / A320 / C919 / C909)",
    "3C": "Regional turboprops / small commuter jets",
}


def img_b64(fn):
    with open(os.path.join(FIG_DIR, fn), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def main():
    airfield = json.load(open(os.path.join(DATA_DIR, "intl_census", "china_276_airfield_class_analysis.json"), "r", encoding="utf-8"))
    hubs = json.load(open(os.path.join(DATA_DIR, "global", "global_hubs_vs_china_benchmark.json"), "r", encoding="utf-8"))
    ctries = json.load(open(os.path.join(DATA_DIR, "global", "china_vs_europe_country_comparison.json"), "r", encoding="utf-8"))
    cn_eu = json.load(open(os.path.join(DATA_DIR, "global", "china_europe_corridor_routes.json"), "r", encoding="utf-8"))

    fig_globe = img_b64("preview_globe_3d_studio.png")
    fig_eu = img_b64("preview_global_eu_v3.png")

    grade_rows = "".join(f"""
      <tr>
        <td style="text-align:center;font-weight:800"><code>{s['grade']}</code></td>
        <td>{GRADE_EN_DESC.get(s['grade'], '')}</td>
        <td style="text-align:center;font-weight:700">{s['total']} ({s['share_pct']}%)</td>
        <td style="text-align:center">{s['named_intl']}</td>
        <td style="text-align:center">{s['active_foreign']}</td>
        <td style="text-align:center;font-weight:700;color:#1d4ed8">{s['cat_1A']}</td>
        <td style="text-align:center;color:#dc2626">{s['cat_1D'] + s['cat_1E']}</td>
        <td style="text-align:center;font-weight:700">{s['avg_foreign_per_named']}</td>
      </tr>
    """ for s in airfield["summary"])

    hub_rows = "".join(f"""
      <tr{' style="background:#eff6ff;font-weight:700"' if h['region']=='中国内地' else ''}>
        <td><strong>{GLOBAL_HUB_EN.get(h['name_cn'], h['name_cn'])}</strong> (<code>{h['iata']}</code>)</td>
        <td>{REGION_EN.get(h['region'], h['region'])}</td>
        <td style="text-align:center">{h['total_dests']}</td>
        <td style="text-align:center">{h['domestic_dests']}</td>
        <td style="text-align:center;font-weight:800;color:#0f2952">{h['intl_dests']}</td>
        <td style="text-align:center">{h['intl_share_pct']}%</td>
        <td style="text-align:center">{h['intl_countries']}</td>
        <td style="text-align:center">{h['avg_intl_min']/60:.1f}h</td>
      </tr>
    """ for h in hubs)

    ctry_rows = "".join(f"""
      <tr{' style="background:#eff6ff;font-weight:700"' if c['cc']=='CN' else ''}>
        <td><strong>{COUNTRY_EN.get(c['country_cn'], c['country_cn']) if c['cc']!='CN' else 'Mainland China'}</strong></td>
        <td style="text-align:center">{c['total_airports_in_db']}</td>
        <td style="text-align:center;font-weight:700">{c['intl_active_airports']}</td>
        <td style="text-align:center">{c['intl_airport_ratio_pct']}%</td>
        <td style="text-align:center">{c['avg_intl_dests_per_intl_ap']}</td>
        <td style="text-align:center">{c['top3_intl_share_pct']}%</td>
        <td>{', '.join(c['top3_hubs'])}</td>
      </tr>
    """ for c in ctries)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>China Mainland Aviation Dynamics (2019 vs 2026) — Executive Report</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f1f5f9; color: #1e293b; line-height: 1.68; font-size: 15px; }}
  .wrap {{ max-width: 1040px; margin: 0 auto; padding: 28px 22px 64px; }}
  .top-nav {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; flex-wrap: wrap; gap: 10px; }}
  .nav-pill {{ text-decoration: none; font-size: 0.84rem; font-weight: 700; padding: 6px 13px; border-radius: 999px; background: #fff; color: #0f2952; border: 1px solid #cbd5e1; }}
  .nav-pill:hover {{ background: #1d4ed8; color: #fff; border-color: #1d4ed8; }}
  .paper {{ background: #fff; border: 1px solid #cbd5e1; border-radius: 14px; padding: 40px 44px; box-shadow: 0 12px 36px rgba(15,23,42,0.06); }}
  .hero {{ background: linear-gradient(135deg, #0b1f3f, #1d4ed8); color: #fff; border-radius: 12px; padding: 32px 36px; margin-bottom: 28px; }}
  .hero h1 {{ font-size: 1.85rem; line-height: 1.3; margin-bottom: 10px; }}
  .hero p {{ color: #dbeafe; font-size: 0.96rem; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 20px; padding-top: 16px; border-top: 1px solid rgba(255,255,255,0.2); }}
  .kpi .v {{ font-size: 1.35rem; font-weight: 800; color: #7dd3fc; }}
  .kpi .l {{ font-size: 0.76rem; color: #cbd5e1; }}
  h2 {{ font-size: 1.35rem; color: #0f2952; margin: 30px 0 12px; padding-bottom: 6px; border-bottom: 2px solid #e2e8f0; }}
  p {{ margin-bottom: 12px; }}
  ul {{ margin: 8px 0 16px 22px; }}
  li {{ margin-bottom: 6px; }}
  .callout {{ background: #eff6ff; border-left: 4px solid #2563eb; padding: 14px 18px; border-radius: 6px; margin: 16px 0; }}
  table {{ width: 100%; border-collapse: collapse; margin: 14px 0 22px; font-size: 0.86rem; }}
  th {{ background: #0f2952; color: #fff; padding: 8px 10px; text-align: left; }}
  td {{ padding: 7px 10px; border-bottom: 1px solid #e2e8f0; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  code {{ background: #e2e8f0; color: #0f2952; padding: 1px 6px; border-radius: 4px; font-family: Consolas, monospace; font-size: 0.9em; }}
  figure {{ margin: 18px 0 24px; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 10px; padding: 10px; }}
  figure img {{ width: 100%; border-radius: 6px; display: block; }}
  figcaption {{ font-size: 0.82rem; color: #475569; margin-top: 8px; }}
  @media (max-width: 760px) {{ .paper {{ padding: 20px; }} .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
</style>
</head>
<body>
<div class="wrap">
  <div class="top-nav">
    <div>
      <a class="nav-pill" href="../index.html?lang=en">🏠 Portal</a>
      <a class="nav-pill" href="../web/globe_3d_studio.html?lang=en">🌐 3D WebGL Globe</a>
      <a class="nav-pill" href="../web/route_map_studio.html?lang=en">🛰️ 2D Route Radar</a>
    </div>
    <div>
      <a class="nav-pill" href="./2019_vs_2026_中国内地民航全维度深度研究总报告.html">切换到完整中文总报告 (11篇) →</a>
    </div>
  </div>

  <article class="paper">
    <header class="hero">
      <h1>China Mainland Aviation Dynamics (2019 vs. 2026): Executive Research Report</h1>
      <p>An empirical cross-examination of 276 Mainland China transport airports, 10,142 historical route comparisons, 8,160 aircraft equipment records, and 4,038 global airports.</p>
      <div class="kpi-grid">
        <div class="kpi"><div class="v">1.529B</div><div class="l">2025 China Airport Pax (+4.8% YoY)</div></div>
        <div class="kpi"><div class="v">79 → 71 → 25</div><div class="l">Named Intl → Active Foreign → ≥10 Cities</div></div>
        <div class="kpi"><div class="v">80.8%</div><div class="l">Airports Physically 4C/4D/3C (No Widebodies)</div></div>
        <div class="kpi"><div class="v">90.1%</div><div class="l">Chinese Carrier Share on 115 CN–EU Routes</div></div>
      </div>
    </header>

    <h2>1. The Core Paradox: Record Volume vs. Sparser Flights & Narrowbody Dominance</h2>
    <p>
      According to CAAC's <em>2025 Civil Transport Airport Production Statistical Bulletin</em>, Mainland China's 270 certified civil airports handled a record <strong>1.529 billion passengers</strong>, with Shanghai Pudong (84.99M) and Guangzhou Baiyun (83.58M) both surpassing 80 million for the first time. Yet everyday travelers outside top-tier hubs perceive fewer flights, vanishing foreign airlines, and an apron dominated by Boeing 737s and Airbus A320s.
    </p>
    <div class="callout">
      <strong>Four structural forces explain this divergence:</strong>
      <ul>
        <li><strong>End of Local Fiscal Subsidies ("3+7+N" Policy):</strong> In 2024, CAAC and NDRC banned local governments from subsidizing international routes outside designated national gateway hubs, abruptly clearing out uneconomic Tier-2/3 long-haul and charter routes.</li>
        <li><strong>The 3.5-Hour High-Speed Rail Threshold (~1,200 km):</strong> 350 km/h rail networks absorbed short-haul flights across eastern and central China, pulling international catchment from secondary capitals (Hefei, Nanchang, Taiyuan, Shijiazhuang) directly into Shanghai Pudong and Beijing Daxing.</li>
        <li><strong>Widebody Freeze & Physical Runway Ceiling:</strong> China's widebody fleet grew minimally post-2019, and <strong>223 of 276 airports (80.8%)</strong> are rated <code>4C/4D/3C</code>—physically incapable of operating modern long-haul widebodies (<code>B777/B787/A350/A330</code>).</li>
        <li><strong>Geopolitical Airspace & Global South Pivot:</strong> Reciprocal US–China flight caps kept trans-Pacific frequencies near 30% of 2019 levels, while Russian airspace bans handed Chinese carriers a decisive time/fuel edge on Europe routes and drove new expansion toward Southeast Asia, Central Asia, the Middle East, and Mexico.</li>
      </ul>
    </div>

    <h2>2. National Census: How Many Airports Are Truly "International" & Airfield Grades (4F–4C)</h2>
    <p>
      Aligning CAAC naming approvals against 2026 Winter/Spring scheduled routes across all <strong>276 active Mainland transport airports</strong> reveals a sharp gap between statutory plaques and actual international operations:
    </p>
    <ul>
      <li><strong>79</strong> airports carry <code>"International Airport"</code> in their name, yet only <strong>71</strong> airports nationwide fly scheduled foreign passenger routes in 2026 (68 named + 3 unnamed active ports: <strong>Dali, Qinhuangdao, Wuyishan</strong>).</li>
      <li>Among the 79 named international airports: <strong>25</strong> are true hubs/trunks (≥10 foreign cities), <strong>22</strong> are regional ports (3–9 cities), <strong>21</strong> rely on just 1–2 lifeline routes (12 fly to only 1 foreign city worldwide, including provincial capital Nanchang), <strong>5</strong> have zero foreign passenger flights (HK/Macau or all-cargo only: Chengdu Shuangliu, Ezhou Huahu, Xuzhou, Nantong, Huai'an), and <strong>6</strong> have zero scheduled international or regional flights (Xining, Zhoushan, Lianyungang, Baotou, Erenhot, Zhanjiang).</li>
    </ul>

    <table>
      <thead>
        <tr>
          <th>ICAO Grade</th>
          <th>Max Aircraft Capability</th>
          <th>CN Total</th>
          <th>Named Intl</th>
          <th>Active Foreign</th>
          <th>True Hub (≥10)</th>
          <th>0 Foreign Pax</th>
          <th>Avg Foreign Cities</th>
        </tr>
      </thead>
      <tbody>{grade_rows}</tbody>
    </table>

    <h2>3. Global Benchmark (4,038 Airports): China vs. Europe, US, Japan & South Korea</h2>
    <p>
      Using the weekly-updated global route database <code>Jonty/airline-route-data</code> (<strong>4,038 airports</strong> with exact carriers, distances, and scheduled flight durations), two major misconceptions dissolve immediately:
    </p>
    <ul>
      <li><strong>The "European Schengen Illusion":</strong> Frankfurt (275 intl destinations, avg <strong>5.1h</strong>) and Amsterdam (269 intl, avg <strong>4.8h</strong>) appear hyper-international because short 1.5h cross-border flights inside Europe count as "international." As a continental economy, China (<strong>27.2%</strong> of airports flying internationally) mirrors the United States (<strong>12.7%</strong>), and Shanghai Pudong's average international flight duration (<strong>8.2h</strong>) matches New York JFK (<strong>8.1h</strong>). Japan averages fewer international destinations per international airport (<strong>9.2</strong>) than China (<strong>12.9</strong>).</li>
      <li><strong>90.1% Chinese Carrier Dominance on China–Europe Direct Routes:</strong> Across all <strong>{cn_eu['total_city_pairs']}</strong> direct city-pairs between Mainland China and 32 European countries (excl. Russia/Belarus), <strong>Chinese carriers fly {cn_eu['cn_only_pairs']} exclusively (88.7%)</strong>, while only {cn_eu['both_fly_pairs']} are shared and {cn_eu['eu_only_pairs']} are European-only—yielding a <strong>{cn_eu['cn_carrier_share_pct']}%</strong> carrier-route share for Chinese airlines due to the 2–4 hour southern detour penalty imposed on European carriers barred from Russian airspace.</li>
    </ul>

    <figure>
      <img src="{fig_eu}" alt="China-Europe Russian Airspace Detour and Global 24 Mega-Hubs"/>
      <figcaption><strong>Figure 1:</strong> Direct China–Europe Siberian corridors (blue, 102 Chinese-exclusive routes) vs. European carriers' forced southern detour over Turkey, the Caucasus, and Central Asia (red dashed, +2–4h per leg).</figcaption>
    </figure>

    <table>
      <thead>
        <tr>
          <th>Global Mega-Hub</th>
          <th>Region</th>
          <th>Total Dests</th>
          <th>Domestic</th>
          <th>Intl Dests</th>
          <th>Intl Share</th>
          <th>Countries</th>
          <th>Avg Intl Flight</th>
        </tr>
      </thead>
      <tbody>{hub_rows}</tbody>
    </table>

    <table>
      <thead>
        <tr>
          <th>Country</th>
          <th>Airports in DB</th>
          <th>Intl-Active Airports</th>
          <th>Intl Airport %</th>
          <th>Avg Intl Dests</th>
          <th>Top-3 Share</th>
          <th>Top-3 International Gateways</th>
        </tr>
      </thead>
      <tbody>{ctry_rows}</tbody>
    </table>

    <figure>
      <img src="{fig_globe}" alt="3D WebGL Rotating Earth Aviation Studio"/>
      <figcaption><strong>Figure 2:</strong> Offline 3D WebGL Earth Studio (<code>web/globe_3d_studio.html?lang=en</code>) showing true spherical trans-Pacific & polar great-circle routes, NASA night-lights texture, and 3D country lighting.</figcaption>
    </figure>
  </article>
</div>
</body>
</html>"""

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated English Executive Report -> {OUT_HTML} ({os.path.getsize(OUT_HTML)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
