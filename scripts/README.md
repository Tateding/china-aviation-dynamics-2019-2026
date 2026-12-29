# ⚙️ Data Processing & Build Pipeline (`scripts/`)

All scripts resolve paths dynamically relative to the repository root (`os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`) and run out of the box on any machine.

## Prerequisites
```bash
pip install -r requirements.txt
# Optional: Node.js (for JS syntax checks in verify_release_v3.py) & Chrome/Edge headless (for PDF export)
```

## Pipeline Execution Order

| Stage | Script | Purpose | Key Output |
| :--- | :--- | :--- | :--- |
| **1. China 276 Census** | `execute_270_airport_intl_census.py` | Fetch bilingual Wikipedia route caches for all 276 active Mainland airports | `data/intl_census/_*_270.json` |
| | `refine_270_intl_census.py` | Whitelist-clean & align 79 named international vs. active foreign routes | `data/intl_census/china_all_276_airports_intl_census_clean.csv` |
| | `analyze_airfield_class_276.py` | Extract `4F/4E/4D/4C/3C` airfield grades & mismatch stats | `data/intl_census/china_276_airfield_class_analysis.json` |
| **2. Global Benchmark** | `analyze_global_benchmark_and_eu_cn.py` | Mine `data/global/airline_routes.json` (4,038 global airports) | `data/global/*.json` (3 benchmark files) |
| **3. Bilingual Dictionaries** | `cn_aviation_dictionary.py` | Canonical deduplicated Chinese city/country/airline dictionary | Shared module |
| | `build_i18n_en.py` | Generate 100%-coverage English i18n dictionary for web apps | `web/i18n_en.js` |
| **4. Reports & Figures** | `generate_10_master_figures.py` / `generate_fig11_and_append_report.py` | Render 11 analytical figures (200 DPI PNG) | `report/figures/fig01..11.png` |
| | `build_unified_master_report.py` | Build full Chinese 11-chapter standalone HTML monograph | `report/2019_vs_2026_...总报告.html` |
| | `build_english_executive_report.py` | Build standalone English Executive Report | `report/China_Aviation_2019_vs_2026_Executive_Report_EN.html` |
| | `build_86_airport_deep_encyclopedia.py` | Build 109-page 86-airport reference encyclopedia | `report/2026_全国86座...深度全书.html` |
| **5. Maps & QA Gate** | `fetch_earth_textures.py` | Bundle NASA Night/Blue-Marble/Topology textures offline | `web/vendor/earth_textures.js` |
| | `build_route_map_data.py` | Compile global coordinate & route graph for 2D/3D studios | `web/route_map_data.js` |
| | `verify_release_v3.py` | Automated release QA (links, Python AST, JS syntax, data invariants) | Console `[PASS]` gate |
