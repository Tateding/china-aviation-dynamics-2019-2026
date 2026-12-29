# 📊 Data Dictionary

Schema and field definitions for all cleaned datasets under `data/`.

---

## 1. Mainland China 276-Airport International Census & Airfield Grades (`data/intl_census/`)

### `china_all_276_airports_intl_census_clean.csv` (276 rows)
All 276 active certified civil transport airports in Mainland China (excluding Hong Kong, Macau, and Taiwan).

| Column | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `province` | String | Province / Municipality / Autonomous Region | `上海市` |
| `city` | String | Served city | `上海市` |
| `iata` | String | 3-letter IATA airport code | `PVG` |
| `icao` | String | 4-letter ICAO airport code | `ZSPD` |
| `name_cn` | String | Official/commercial Chinese airport name | `上海浦东国际机场` |
| `named_international` | Enum | Whether `"国际机场"` (International Airport) is in its name (`是`/`否`) | `是` |
| `category` | String | 2026 alignment tier (`1A`–`1E`, `2A`, `2B`) | `1A_...` |
| `foreign_pax_dests_2026` | Integer | Scheduled foreign passenger cities served (2026 Winter/Spring) | `97` |
| `hkmotw_pax_dests_2026` | Integer | Scheduled HK/Macau/Taiwan passenger cities served | `4` |
| `total_intl_reg_pax_dests_2026` | Integer | Combined foreign + HK/Macau/Taiwan cities | `101` |
| `foreign_airlines_en_2026` | Integer | Active foreign carriers serving the airport | `56` |
| `has_intl_cargo` | Enum | Regular international all-cargo freighter operations (`是`/`否`) | `是` |
| `is_air_port` | Enum | Approved national international air port (`是`/`否`) | `是` |
| `airfield_class` | Enum | ICAO Aerodrome Reference Code (`4F` / `4E` / `4D` / `4C` / `3C`) | `4F` |
| `sample_foreign_dests` | String | Pipe-delimited sample of active foreign destinations | `London \| Tokyo \| ...` |
| `rename_note` | String | CAAC 2023–2026 renaming or relocation notes | `2025 renamed Tianshan` |

### `china_named_vs_actual_intl_alignment_2026.csv` (86 rows)
Focused subset of all **79 named international airports** + **7 unnamed active ports** (same schema).

### `china_276_airfield_class_analysis.json`
Cross-tabulation of all 276 airports by `4F / 4E / 4D / 4C / 3C` grade vs. international naming, active foreign routes, and hardware-vs-route mismatches.

---

## 2. 28-Airport Historical Route Diff: Dec 2019 vs. Dec 2026 (`data/wiki_diff/`)

### `master_26_airports_2019_vs_2026_routes.csv` (10,142 rows; legacy filename retains `26`, covers 28 airports)
| Column | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `airport_iata` | String | Origin airport IATA code | `PVG` |
| `tier` | Enum | City/airport tier (`一线` / `二线` / `三线`) | `一线` |
| `airline` | String | Operating carrier name | `Lufthansa` |
| `airline_type` | Enum | Carrier origin (`内地航司` / `外航/港澳台航司`) | `外航/港澳台航司` |
| `destination` | String | Destination city/airport | `Frankfurt` |
| `dest_scope` | Enum | Geographic scope (`国内内地` / `国际航点` / `港澳台地区`) | `国际航点` |
| `in_2019` / `in_2026` | Integer | Active in Dec 2019 / Dec 2026 (`1` or `0`) | `1` |
| `diff_status` | Enum | Route lifecycle (`Retained` / `Lost` / `Added`) | `Retained` |

---

## 3. Global 4,038-Airport Benchmark & China–Europe Corridor (`data/global/`)

- `airline_routes.json` (21.89 MB, from `Jonty/airline-route-data`): Weekly-updated global passenger route network across 4,038 airports (exact carriers, great-circle distance `km`, scheduled flight duration `min`).
- `global_hubs_vs_china_benchmark.json`: 24 global mega-hubs head-to-head comparison.
- `china_vs_europe_country_comparison.json`: 10-country structural benchmark (CN, US, UK, DE, FR, ES, IT, TR, JP, KR).
- `china_europe_corridor_routes.json`: All 115 direct Mainland China ↔ Europe (32 countries, excl. Russia/Belarus) routes with Chinese vs. European carrier split (90.1% Chinese carrier share).

---

## 4. Macro Time-Series, Fleet Equipment & Hub Deep Dives (`data/` & `data/openflights/`)

- `openflights/{routes,planes,airports,airlines}.dat`: 8,160 China-origin equipment records.
- `macro_comparison_2019_2026.csv`, `hub_airports_2019_2026.csv`, `international_corridors_2019_2026.csv`, `distance_bands_hsr_impact.csv`: CAAC/MOT macro indicators and HSR distance bands.
- `flight_aircraft_benchmarks_2019_2026.json` & `airport_deep_dives_18.json`: 36 benchmark flight-number/aircraft comparisons and 18 hub profiles.
