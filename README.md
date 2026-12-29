<div align="center">

**English** | [简体中文](./README.zh.md)

# ✈️ China Mainland Aviation Dynamics (2019–2026)
### 4,038 Global Airports · 276 Mainland China Airports · Interactive 3D WebGL Globe & 2D Route Radar

[![Live Demo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-2563eb)](https://tateding.github.io/china-aviation-dynamics-2019-2026/)
[![Offline Ready](https://img.shields.io/badge/Offline-100%25%20Zero%20CDN-0ea5e9)](#quick-start)
[![3D WebGL](https://img.shields.io/badge/3D%20Globe-Three.js%20%2F%20Globe.gl-6366f1)](#visual-preview)
[![Global DB](https://img.shields.io/badge/Global%20DB-4%2C038%20Airports-10b981)](#what-questions-does-this-project-answer)
[![China Census](https://img.shields.io/badge/China%20Census-276%20Airports%20%7C%204F--4C-f59e0b)](#what-questions-does-this-project-answer)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate)](./LICENSE)

</div>

> An open-data research and interactive visualization suite examining how Mainland China's passenger flight network, aircraft fleet, airport hierarchy (`4F/4E/4D/4C`), and global connectivity changed between **2019 and 2026**—benchmarked against **4,038 airports worldwide**.
> **100% static & offline-ready** (zero external CDN or backend required), with **one-click `EN / 中文` live switching** across the portal, 3D Earth, and 2D Radar apps.

---

## 🎯 What Questions Does This Project Answer?

| Core Question | Common Perception | What the Aligned Open Data Actually Shows |
| :--- | :--- | :--- |
| **1. Record passenger volume, yet flights feel sparser & dominated by B737/A320?** | "Civil aviation must be shrinking." | Total throughput hit a record **1.529B in 2025**, but growth concentrated heavily in Beijing/Shanghai/Guangzhou/Shenzhen/Chengdu and long-haul western routes. After local route subsidies ended in 2024, widebody deliveries stalled, and high-speed rail absorbed trips under 3.5h (~1,200 km), Tier-2/3 airports hollowed out. Physically, **80.8% of China's 276 airports (223)** are `4C/4D/3C` and cannot handle modern long-haul widebodies (`B777/B787/A350/A330`). |
| **2. How many Mainland airports are *truly* "International Airports"?** | "Dozens of prefecture cities carry the 'International Airport' plaque." | Out of **276** active Mainland transport airports, **79** carry `"International Airport"` in their name, yet only **71** actually fly scheduled foreign passenger routes in 2026 (including **3** without `"International"` in their name: Dali, Qinhuangdao, Wuyishan). Only **25** serve ≥10 foreign cities; **21** hang on with 1–2 narrowbody routes; **11** named international airports have **0** scheduled foreign passenger flights. |
| **3. How does China compare globally against Europe, the US, Japan & South Korea?** | "Europe has international airports everywhere; China is over-concentrated." | On the same **4,038-airport** global dataset (`Jonty/airline-route-data`), European hubs look hyper-international because crossing small Schengen borders takes 1.5h (Frankfurt avg intl flight: **5.1h**; Amsterdam: **4.8h**). China (**27.2%** of airports with intl routes) behaves like a continental giant alongside the US (**12.7%**): Shanghai Pudong's avg intl flight is **8.2h**, matching New York JFK (**8.1h**), and Japan averages fewer intl destinations per intl airport (**9.2**) than China (**12.9**). |
| **4. Where did China's international capacity actually move?** | "Global connectivity is simply disappearing." | Capacity shifted sharply toward Southeast Asia, Central Asia, the Middle East, Eastern Europe, and Mexico. Due to reciprocal Russian airspace bans adding 2–4 hours to European carriers' southern detours, **Chinese carriers operate 102 of 115 direct China–Europe city-pairs exclusively (90.1% carrier-route share)**. |

---

## 🌌 Visual Preview

### 1. 3D WebGL Rotating Earth Studio (NASA Night-Lights / Blue Marble · True Polar & Trans-Pacific Great Circles · 3D Country Lighting)
![3D WebGL Globe Studio](./report/figures/preview_globe_3d_en.png)

### 2. China–Europe Russian Airspace Detour & Global 24 Mega-Hubs Benchmark (4,038-Airport Dataset)
![China-Europe Russian Airspace Detour](./report/figures/preview_global_eu_v3.png)

### 3. National 276-Airport Census: Statutory "International Airport" Plaque vs. 2026 Actual Foreign Routes
![276 Airports International Alignment Census](./report/figures/fig11_intl_airports_name_vs_reality.png)

---

## 🚀 Quick Start

### Option 1: Open Locally (Zero Installation)
- Open [`index.html`](./index.html) directly in Chrome / Edge / Safari (or double-click [`launch_studio.bat`](./launch_studio.bat) on Windows).
- Defaults to **English**; click **`EN / 中文`** in the top bar of any app to switch languages instantaneously (persisted via `localStorage`, or append `?lang=en` / `?lang=zh` to any URL):
  - 🌐 **3D WebGL Globe Studio**: [`web/globe_3d_studio.html?lang=en`](./web/globe_3d_studio.html)
  - 🛰️ **2D Dynamic Route Radar Studio**: [`web/route_map_studio.html?lang=en`](./web/route_map_studio.html)
  - 📄 **English Executive Report**: [`report/China_Aviation_2019_vs_2026_Executive_Report_EN.html`](./report/China_Aviation_2019_vs_2026_Executive_Report_EN.html)
  - 📘 **Full Chinese Monograph (11 Chapters + 13 Figures)**: [HTML](./report/2019_vs_2026_中国内地民航全维度深度研究总报告.html) | [PDF](./report/2019_vs_2026_中国内地民航全维度深度研究总报告.pdf)
  - 📚 **109-Page 86-Airport Chinese Encyclopedia**: [HTML](./report/2026_全国86座国际及口岸机场逐座国家航点频次深度全书.html) | [PDF](./report/2026_全国86座国际及口岸机场逐座国家航点频次深度全书.pdf)

### Option 2: Deploy to GitHub Pages (30 Seconds)
All frontend assets (`globe.gl`, NASA Earth textures, `echarts`, GeoJSON maps, and JSON bundles) are bundled locally in `web/vendor/`. Push to GitHub and enable **Settings → Pages → Deploy from `main` branch `/`**.

---

## 🗂️ Repository Structure

```text
airport/
├── index.html                                  # 🏠 Bilingual Project Portal (EN / 中文)
├── README.md / README.zh.md                    # 📄 English (default) & Simplified Chinese READMEs
├── requirements.txt / LICENSE / .gitignore     # 📦 Python dependencies & MIT license
├── web/                                        # 🛰️ 100% Offline Bilingual Web Apps
│   ├── globe_3d_studio.html / .js              #    3D WebGL Earth (NASA Night/Blue + 4F-4C filter)
│   ├── route_map_studio.html / .css / .js      #    2D Dynamic Route Radar (6 modes + Dual-Airport PK)
│   ├── route_map_data.js & i18n_en.js          #    Clean coordinate graph (0 missing) & EN dictionary
│   ├── index.html                              #    Classic 18-Hub Analytics Dashboard
│   └── vendor/                                 #    Bundled globe.gl, earth_textures, echarts, maps_bundle
├── report/                                     # 📘 English Executive Report + Full Chinese Monographs
│   ├── China_Aviation_2019_vs_2026_Executive_Report_EN.html
│   ├── 2019_vs_2026_中国内地民航全维度深度研究总报告.html / .pdf
│   ├── 2026_全国86座国际及口岸机场逐座国家航点频次深度全书.html / .pdf
│   └── figures/                                #    11 analytical figures (200 DPI) + live previews
├── data/                                       # 📊 Cleaned Open Datasets
│   ├── DATA_DICTIONARY.md                      #    Schema & variable definitions
│   ├── global/                                 #    4,038 global airports + 24 hubs + 115 CN–EU routes
│   ├── intl_census/                            #    276 CN airports intl alignment + 4F/4E/4D/4C grades
│   ├── wiki_diff/                              #    28 airports 2019 vs 2026 route diff (10,142 rows)
│   ├── openflights/                            #    8,160 China-origin aircraft equipment records
│   └── raw/                                    #    OurAirports global airport coordinates
└── scripts/                                    # ⚙️ Portable Python Pipeline & Automated QA (`verify_release_v3.py`)
```

---

## ⚖️ Data Sources & Methodological Boundaries

- **Sources**: CAAC *2025 Civil Transport Airport Production Statistical Bulletin*, OAG 2026 Global Megahub reports, Eurocontrol Russian airspace analyses, `Jonty/airline-route-data` (4,038 global airports), `OurAirports`, `OpenFlights`, and bilingual Wikipedia historical revision diffs (Dec 2019 vs. Dec 2026).
- **Boundaries**: Destinations, carriers, airfield classes (`4F/4E/4D/4C`), distances, and global benchmarks are empirically aligned from open datasets. Weekly frequency bands for smaller Tier-3 ports are transparent estimates derived from carrier-route counts rather than proprietary paid OAG/Cirium daily schedules.

---

## 📄 License

Released under the [MIT License](./LICENSE).
