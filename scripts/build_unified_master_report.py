# -*- coding: utf-8 -*-
r"""
构建单一、完整、自包含的旗舰级 HTML 与 PDF 研究专著：
《2019 vs 2026 中国内地民航航班、机型与一二三线枢纽重构全维度深度研究总报告》
- 10 张 200 DPI 高清计量大图以 Base64 完整内嵌（单文件零外部依赖，拷贝到任何电脑均可直接阅读）
- 兼顾屏幕阅读（左侧悬浮目录导航）与 A4 出版级 PDF 印刷排版（@media print 自动隐藏侧栏、精确控制分页与色彩保留）
- 深度覆盖：纵向四阶段演进、三大统计幻觉因果机制、洛伦兹曲线与基尼系数政治经济学、窄体垄断与宽体冻结的机队精算学、
  俄罗斯领空几何成本墙、港澳台内部断裂根源、3.5小时高铁无差异曲线、一二三线 26 座代表机场逐座解剖、以及全量数据附表
"""

import base64
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
FIG_DIR = os.path.join(BASE_DIR, "report", "figures")
OUT_HTML = os.path.join(BASE_DIR, "report", "2019_vs_2026_中国内地民航全维度深度研究总报告.html")


def load_json(rel_path):
    with open(os.path.join(DATA_DIR, rel_path), "r", encoding="utf-8") as f:
        return json.load(f)


def img_b64(filename):
    path = os.path.join(FIG_DIR, filename)
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def md_bold(s):
    import re
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)


def build_html():
    dives_18 = load_json("airport_deep_dives_18.json")
    flights_36 = load_json("flight_aircraft_benchmarks_2019_2026.json")
    fleet_10 = load_json("fleet_structure_2019_2026.json")
    wiki_28 = load_json(os.path.join("wiki_diff", "master_26_airports_diff_summary.json"))
    deep = load_json("deep_mined_metrics.json")
    intl_86 = load_json(os.path.join("intl_census", "china_named_vs_actual_intl_alignment_2026.json"))
    airfield_276 = load_json(os.path.join("intl_census", "china_276_airfield_class_analysis.json"))
    grade_by_iata = airfield_276.get("grade_by_iata", {})
    grade_desc_map = {
        "4F": "可起降 A380 / B747-8 等超大型宽体客货机（全球最高民用等级）",
        "4E": "可起降 B777 / B787 / A350 / A330 现代远程宽体机（洲际客运准入门槛）",
        "4D": "仅能起降 B757 / B767 等老式窄/中宽体，放不下主流远程宽体机",
        "4C": "物理硬锁仅限 B737 / A320 / C919 / C909 单通道窄体机",
        "3C": "小型支线与涡桨客机",
    }
    airfield_rows_html = "".join(f"""
      <tr>
        <td style="text-align:center;font-weight:800;color:#0f2952"><code>{s['grade']}</code></td>
        <td>{grade_desc_map.get(s['grade'], '')}</td>
        <td style="text-align:center;font-weight:700">{s['total']} 座 ({s['share_pct']}%)</td>
        <td style="text-align:center">{s['named_intl']} 座</td>
        <td style="text-align:center">{s['active_foreign']} 座</td>
        <td style="text-align:center;font-weight:700;color:#1d4ed8">{s['cat_1A']} 座</td>
        <td style="text-align:center">{s['cat_1C']} 座</td>
        <td style="text-align:center;color:#dc2626">{s['cat_1D'] + s['cat_1E']} 座</td>
        <td style="text-align:center;font-weight:700">{s['avg_foreign_per_named']} 城</td>
      </tr>
    """ for s in airfield_276.get("summary", []))
    global_hubs = load_json(os.path.join("global", "global_hubs_vs_china_benchmark.json"))
    global_countries = load_json(os.path.join("global", "china_vs_europe_country_comparison.json"))
    cn_eu_corr = load_json(os.path.join("global", "china_europe_corridor_routes.json"))
    churn_by_iata = {c["iata"]: c for c in deep["airport_churn_28"]}

    figs = {
        f"fig{i:02d}": img_b64(fn)
        for i, fn in enumerate([
            "fig01_macro_scissors.png",
            "fig02_lorenz_gini_concentration.png",
            "fig03_tier123_4d_collapse.png",
            "fig04_openflights_equipment_monopoly.png",
            "fig05_28airports_churn_jaccard.png",
            "fig06_airline_ecosystem_shift.png",
            "fig07_pvg_deep_anatomy.png",
            "fig08_12corridors_and_hmt_split.png",
            "fig09_hub_reshuffle_and_dual_cities.png",
            "fig10_hsr_distance_killzone.png",
            "fig11_intl_airports_name_vs_reality.png",
        ], 1)
    }
    figs["globe3d"] = img_b64("preview_globe_3d_studio.png")
    figs["eu_detour"] = img_b64("preview_global_eu_v3.png")

    global_hub_rows_html = "".join(f"""
      <tr{' style="background:#eff6ff;font-weight:700"' if h['region']=='中国内地' else ''}>
        <td><strong>{h['name_cn']}</strong> (<code>{h['iata']}</code>)</td>
        <td>{h['region']}</td>
        <td style="text-align:center">{h['total_dests']}</td>
        <td style="text-align:center">{h['domestic_dests']}</td>
        <td style="text-align:center;font-weight:800;color:#0f2952">{h['intl_dests']}</td>
        <td style="text-align:center">{h['intl_share_pct']}%</td>
        <td style="text-align:center">{h['intl_countries']} 国</td>
        <td style="text-align:center">{h['intl_airlines']}</td>
        <td style="text-align:center">{int(h['avg_intl_min'])} 分钟 ({h['avg_intl_min']/60:.1f}h)</td>
      </tr>
    """ for h in global_hubs)

    global_ctry_rows_html = "".join(f"""
      <tr{' style="background:#eff6ff;font-weight:700"' if c['cc']=='CN' else ''}>
        <td><strong>{c['country_cn']}</strong></td>
        <td style="text-align:center">{c['total_airports_in_db']} 座</td>
        <td style="text-align:center;font-weight:800">{c['intl_active_airports']} 座</td>
        <td style="text-align:center">{c['intl_airport_ratio_pct']}%</td>
        <td style="text-align:center">{c['avg_intl_dests_per_intl_ap']} 点</td>
        <td style="text-align:center">{c['top3_intl_share_pct']}%</td>
        <td>{'、'.join(c['top3_hubs'])}</td>
      </tr>
    """ for c in global_countries)

    # Build 86-Airport International Census Alignment Table HTML
    cat_badge_map = {
        "1A": ("tag-green", "1A 真国际枢纽/干线(≥10城)"),
        "1B": ("tag-green", "1B 区域常态国际(3-9城)"),
        "1C": ("tag-amber", "1C 微弱独苗保牌(1-2城)"),
        "1D": ("tag-amber", "1D 仅港澳台或纯货运(0外客)"),
        "1E": ("tag-red", "1E 空壳挂牌(0境外定期航班)"),
        "2A": ("tag-green", "2A 无名有实口岸(名不带国际)"),
    }
    intl_86_rows_html = ""
    for idx_i, item in enumerate(intl_86, 1):
        ck2 = item["category"][:2]
        b_cls, b_lbl = cat_badge_map.get(ck2, ("tag-amber", item["category"]))
        prov_short = item["province"].replace("维吾尔自治区", "").replace("壮族自治区", "").replace("回族自治区", "").replace("自治区", "").replace("省", "").replace("市", "")
        dest_preview = item["sample_foreign_dests"] or item["sample_hkmotw_dests"] or ("国际全货机常态化口岸" if item["has_intl_cargo"] == "是" else "2026无常态定期境外客货航班")
        if item["rename_note"]:
            dest_preview += f" <span class='muted'>({item['rename_note']})</span>"
        intl_86_rows_html += f"""
        <tr>
          <td style="text-align:center">{idx_i}</td>
          <td>{prov_short}</td>
          <td><strong>{item['name_cn']}</strong> (<code>{item['iata']}</code> · <code>{grade_by_iata.get(item['iata'], '4C')}</code>)</td>
          <td style="text-align:center;font-weight:700">{item['named_international']}</td>
          <td><span class="tag-badge {b_cls}">{b_lbl}</span></td>
          <td style="text-align:center;font-weight:800;color:{'#dc2626' if item['foreign_pax_dests_2026']==0 else '#0f2952'}">{item['foreign_pax_dests_2026']}</td>
          <td style="text-align:center">{item['hkmotw_pax_dests_2026']}</td>
          <td style="text-align:center">{item['has_intl_cargo']}</td>
          <td>{dest_preview}</td>
        </tr>
        """

    # Build 18 Tier-1 & Tier-2 Airport Deep-Dive HTML Cards
    dives_html_parts = []
    for d in dives_18:
        fl_items = "".join(f"<li>{md_bold(item)}</li>" for item in d["flights_and_aircraft"])
        dives_html_parts.append(f"""
        <div class="airport-dossier">
          <div class="dossier-header">
            <div>
              <span class="dossier-cat">{d['group']}</span>
              <h4>{d['order']}. {d['name']} <span class="code-tag">{d['iata'].replace('_VS_', ' vs ')}</span></h4>
              <div class="dossier-sub">{md_bold(d['headline'])}</div>
            </div>
            <div class="dossier-metric">{md_bold(d['metrics_snapshot'])}</div>
          </div>
          <div class="dossier-flights">
            <strong>代表性航班号与执飞机型实录（2019 → 2026）：</strong>
            <ul>{fl_items}</ul>
          </div>
          <div class="dossier-tri-grid">
            <div class="tri-box">
              <div class="tri-title">① 怎么回事（表象与现场实况）</div>
              <p>{md_bold(d['what_happened'])}</p>
            </div>
            <div class="tri-box">
              <div class="tri-title">② 为什么（深层物理、财政与博弈根源）</div>
              <p>{md_bold(d['root_cause'])}</p>
            </div>
            <div class="tri-box highlight">
              <div class="tri-title">③ 怎么理解（全国棋盘定位与转型出路）</div>
              <p>{md_bold(d['how_to_understand'])}</p>
            </div>
          </div>
        </div>
        """)
    dives_18_html = "\n".join(dives_html_parts)

    # Build 36 Benchmark Flights Table HTML
    flights_rows_html = "".join(f"""
      <tr>
        <td><code>{fl['flight_no']}</code></td>
        <td>{fl['airline']}</td>
        <td><strong>{fl['route_cn']}</strong><br/><span class="muted">{fl['route_iata']}</span></td>
        <td>{fl['aircraft_2019']}</td>
        <td><strong>{fl['aircraft_2026']}</strong></td>
        <td style="text-align:center;font-weight:700">{fl['freq_2019_wk']} → {fl['freq_2026_wk']}</td>
        <td><span class="tag-badge {'tag-red' if fl['freq_2026_wk']==0 else ('tag-green' if fl['freq_2026_wk']>=fl['freq_2019_wk'] else 'tag-amber')}">{fl['evolution_tag']}</span></td>
        <td>{fl['mechanism']}</td>
      </tr>
    """ for fl in flights_36)

    # Build 28 Airports Full Wiki Diff Summary Table HTML
    wiki_rows_html = ""
    for w in wiki_28:
        ch = churn_by_iata.get(w["iata"], {})
        delta_i = w["intl_reg_delta"]
        cls_d = "pos" if delta_i > 0 else ("neg" if delta_i < -10 else "")
        wiki_rows_html += f"""
        <tr>
          <td><strong>{w['name_cn']}</strong> (<code>{w['iata']}</code>)</td>
          <td>{w['tier']}</td>
          <td style="text-align:center">{w['foreign_airlines_2019']} → <strong>{w['foreign_airlines_2026']}</strong></td>
          <td style="text-align:center">{w['intl_reg_dests_2019']} → <strong>{w['intl_reg_dests_2026']}</strong> (<span class="{cls_d}">{delta_i:+d}</span>)</td>
          <td style="text-align:center">留{ch.get('retained_dests',0)} / <span class="neg">亡{ch.get('lost_dests',0)}</span> / <span class="pos">新{ch.get('added_dests',0)}</span></td>
          <td style="text-align:center">{w['hk_mo_tw_dests_2019']} → <strong>{w['hk_mo_tw_dests_2026']}</strong></td>
          <td class="small-cell">{w['lost_intl_dests'][:95] or '—'}</td>
          <td class="small-cell">{w['gained_intl_dests'][:95] or '—'}</td>
        </tr>
        """

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>2019 vs 2026 中国内地民航全维度深度研究总报告</title>
<style>
  :root {{
    --ink: #0f172a;
    --ink-body: #1e293b;
    --ink-muted: #64748b;
    --navy: #0f2952;
    --blue: #1d4ed8;
    --cyan-dark: #0369a1;
    --emerald: #047857;
    --crimson: #be123c;
    --amber: #b45309;
    --paper: #ffffff;
    --canvas: #f1f5f9;
    --box-bg: #f8fafc;
    --border: #cbd5e1;
    --border-light: #e2e8f0;
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}

  body {{
    font-family: "PingFang SC", "Microsoft YaHei", "Source Han Sans SC", -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--canvas);
    color: var(--ink-body);
    line-height: 1.76;
    font-size: 15px;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}

  .layout-shell {{
    display: flex;
    max-width: 1440px;
    margin: 0 auto;
    gap: 24px;
    padding: 24px;
  }}

  /* Sticky Sidebar TOC for Screen */
  .toc-sidebar {{
    width: 270px;
    flex-shrink: 0;
    position: sticky;
    top: 20px;
    align-self: flex-start;
    max-height: calc(100vh - 40px);
    overflow-y: auto;
    background: var(--paper);
    border: 1px solid var(--border-light);
    border-radius: 12px;
    padding: 18px 16px;
    box-shadow: 0 4px 18px rgba(15, 23, 42, 0.06);
  }}

  .toc-title {{
    font-size: 0.88rem;
    font-weight: 800;
    color: var(--navy);
    letter-spacing: 0.03em;
    padding-bottom: 10px;
    margin-bottom: 10px;
    border-bottom: 2px solid var(--navy);
  }}

  .toc-list {{ list-style: none; display: flex; flex-direction: column; gap: 6px; }}
  .toc-list a {{
    display: block;
    text-decoration: none;
    font-size: 0.81rem;
    color: #334155;
    padding: 5px 8px;
    border-radius: 6px;
    line-height: 1.4;
    transition: all 0.15s;
  }}
  .toc-list a:hover {{ background: #eff6ff; color: var(--blue); font-weight: 600; }}
  .toc-list .toc-sub {{ padding-left: 18px; font-size: 0.76rem; color: var(--ink-muted); }}

  /* Main Monograph Paper */
  .monograph {{
    flex: 1;
    min-width: 0;
    background: var(--paper);
    border: 1px solid var(--border-light);
    border-radius: 14px;
    padding: 48px 56px;
    box-shadow: 0 10px 32px rgba(15, 23, 42, 0.08);
  }}

  @media (max-width: 1120px) {{
    .layout-shell {{ flex-direction: column; padding: 12px; }}
    .toc-sidebar {{ position: static; width: 100%; max-height: none; }}
    .monograph {{ padding: 28px 22px; }}
  }}

  /* Cover Banner */
  .cover-hero {{
    background: linear-gradient(135deg, #091936 0%, #0f2952 58%, #163e73 100%);
    color: #ffffff;
    border-radius: 12px;
    padding: 40px 44px;
    margin-bottom: 36px;
    position: relative;
    overflow: hidden;
  }}

  .cover-kicker {{
    display: inline-block;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    background: rgba(56, 189, 248, 0.2);
    border: 1px solid rgba(125, 211, 252, 0.45);
    color: #bae6fd;
    padding: 4px 12px;
    border-radius: 999px;
    margin-bottom: 14px;
  }}

  .cover-hero h1 {{
    font-size: 2.05rem;
    line-height: 1.32;
    font-weight: 800;
    margin-bottom: 14px;
    color: #f8fafc;
  }}

  .cover-subtitle {{
    font-size: 1.02rem;
    color: #cbd5e1;
    line-height: 1.68;
    margin-bottom: 24px;
    max-width: 920px;
  }}
  .cover-hero strong {{ color: #7dd3fc; font-weight: 700; }}

  .cover-meta-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    padding-top: 20px;
    border-top: 1px solid rgba(255, 255, 255, 0.16);
  }}

  .meta-item .num {{ font-size: 1.35rem; font-weight: 800; color: #38bdf8; }}
  .meta-item .lbl {{ font-size: 0.78rem; color: #cbd5e1; margin-top: 2px; }}

  /* Typography & Section Headings */
  .chapter {{
    margin-top: 44px;
    padding-top: 28px;
    border-top: 2px solid var(--border-light);
  }}

  .chapter-num {{
    display: inline-block;
    font-size: 0.78rem;
    font-weight: 800;
    color: var(--blue);
    background: #dbeafe;
    padding: 3px 10px;
    border-radius: 6px;
    margin-bottom: 8px;
    letter-spacing: 0.04em;
  }}

  h2 {{
    font-size: 1.52rem;
    color: var(--navy);
    font-weight: 800;
    line-height: 1.35;
    margin-bottom: 16px;
  }}

  h3 {{
    font-size: 1.16rem;
    color: #0f172a;
    font-weight: 700;
    margin: 24px 0 10px;
    padding-left: 11px;
    border-left: 4px solid var(--blue);
    line-height: 1.4;
  }}

  p {{ margin-bottom: 13px; text-align: justify; }}
  ul, ol {{ margin: 8px 0 16px 22px; }}
  li {{ margin-bottom: 7px; }}
  strong {{ color: #0f172a; }}
  code {{
    font-family: "Consolas", "JetBrains Mono", monospace;
    background: #f1f5f9;
    color: #0f2952;
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 0.88em;
    font-weight: 600;
  }}

  /* Callout Boxes */
  .callout {{
    background: var(--box-bg);
    border-left: 4.5px solid var(--blue);
    border-top: 1px solid var(--border-light);
    border-right: 1px solid var(--border-light);
    border-bottom: 1px solid var(--border-light);
    border-radius: 0 10px 10px 0;
    padding: 16px 20px;
    margin: 18px 0;
    break-inside: avoid;
  }}
  .callout.why-box {{ border-left-color: #d97706; background: #fffbeb; }}
  .callout.verdict-box {{ border-left-color: #059669; background: #ecfdf5; }}
  .callout.warn-box {{ border-left-color: #e11d48; background: #fff1f2; }}

  .callout-title {{
    font-weight: 800;
    font-size: 0.96rem;
    margin-bottom: 6px;
    color: var(--ink);
  }}

  /* Figure Blocks */
  .figure-card {{
    margin: 22px 0 26px;
    background: #0b1324;
    border: 1px solid #1e293b;
    border-radius: 11px;
    padding: 12px;
    box-shadow: 0 6px 20px rgba(15, 23, 42, 0.14);
    break-inside: avoid;
  }}
  .figure-card img {{
    width: 100%;
    height: auto;
    display: block;
    border-radius: 6px;
  }}
  .figure-caption {{
    margin-top: 9px;
    padding: 4px 8px 2px;
    font-size: 0.82rem;
    color: #cbd5e1;
    line-height: 1.55;
  }}
  .figure-caption strong {{ color: #7dd3fc; }}

  /* Causal Chain Grid */
  .causal-grid {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 10px;
    margin: 18px 0 22px;
    break-inside: avoid;
  }}
  @media (max-width: 900px) {{ .causal-grid {{ grid-template-columns: 1fr; }} }}
  .causal-step {{
    background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
    border: 1px solid var(--border);
    border-top: 4px solid var(--navy);
    border-radius: 8px;
    padding: 12px;
    font-size: 0.83rem;
  }}
  .causal-step .st-num {{ font-size: 0.73rem; font-weight: 800; color: var(--blue); margin-bottom: 4px; }}
  .causal-step .st-head {{ font-weight: 800; color: var(--ink); margin-bottom: 6px; font-size: 0.9rem; }}

  /* Academic Data Tables */
  .table-wrap {{
    margin: 16px 0 22px;
    overflow-x: auto;
  }}
  table.report-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.82rem;
    line-height: 1.5;
  }}
  .report-table th {{
    background: var(--navy);
    color: #ffffff;
    font-weight: 700;
    text-align: left;
    padding: 9px 10px;
    border: 1px solid #1e3a5f;
  }}
  .report-table td {{
    padding: 8px 10px;
    border: 1px solid var(--border-light);
    vertical-align: top;
  }}
  .report-table tr:nth-child(even) td {{ background: #f8fafc; }}
  .report-table tr {{ break-inside: avoid; }}
  .pos {{ color: var(--emerald); font-weight: 700; }}
  .neg {{ color: var(--crimson); font-weight: 700; }}
  .muted {{ color: var(--ink-muted); font-size: 0.76rem; }}
  .small-cell {{ font-size: 0.75rem; color: #334155; max-width: 210px; }}

  .tag-badge {{
    display: inline-block;
    padding: 2px 7px;
    border-radius: 999px;
    font-size: 0.73rem;
    font-weight: 700;
    white-space: nowrap;
  }}
  .tag-red {{ background: #ffe4e6; color: #be123c; }}
  .tag-green {{ background: #d1fae5; color: #047857; }}
  .tag-amber {{ background: #fef3c7; color: #b45309; }}

  /* Airport Dossier Cards */
  .airport-dossier {{
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 18px 20px;
    margin: 18px 0;
    background: #ffffff;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    break-inside: avoid;
  }}
  .dossier-header {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-start;
    gap: 10px;
    padding-bottom: 11px;
    margin-bottom: 11px;
    border-bottom: 1px solid var(--border-light);
  }}
  .dossier-cat {{ font-size: 0.74rem; font-weight: 800; color: var(--blue); text-transform: uppercase; }}
  .dossier-header h4 {{ font-size: 1.12rem; color: var(--navy); margin: 2px 0 4px; }}
  .code-tag {{ font-size: 0.82rem; background: #e2e8f0; color: #0f172a; padding: 1px 7px; border-radius: 5px; margin-left: 6px; }}
  .dossier-sub {{ font-size: 0.9rem; font-weight: 700; color: var(--emerald); }}
  .dossier-metric {{
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    color: #1e3a8a;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 6px 11px;
    border-radius: 8px;
  }}
  .dossier-flights {{
    background: #f8fafc;
    border: 1px solid var(--border-light);
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 12px;
    font-size: 0.83rem;
  }}
  .dossier-flights ul {{ margin: 6px 0 2px 18px; }}
  .dossier-tri-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 11px;
  }}
  @media (max-width: 860px) {{ .dossier-tri-grid {{ grid-template-columns: 1fr; }} }}
  .tri-box {{
    background: #f8fafc;
    border: 1px solid var(--border-light);
    border-radius: 8px;
    padding: 10px 12px;
    font-size: 0.82rem;
  }}
  .tri-box.highlight {{ background: #ecfdf5; border-color: #a7f3d0; }}
  .tri-box p {{ margin-bottom: 0; line-height: 1.6; }}
  .tri-title {{ font-weight: 800; color: var(--navy); margin-bottom: 5px; font-size: 0.83rem; }}

  /* Two-column analytical comparison cards */
  .two-col-cards {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin: 14px 0 18px;
    break-inside: avoid;
  }}
  @media (max-width: 820px) {{ .two-col-cards {{ grid-template-columns: 1fr; }} }}
  .mini-card {{
    background: var(--box-bg);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 14px 16px;
    font-size: 0.85rem;
  }}
  .mini-card h4 {{ color: var(--navy); font-size: 0.96rem; margin-bottom: 7px; }}

  /* Equation Box */
  .formula-box {{
    background: #f8fafc;
    border: 1px dashed #94a3b8;
    border-radius: 8px;
    padding: 12px 18px;
    margin: 14px 0;
    text-align: center;
    font-family: "Cambria Math", "Times New Roman", serif;
    font-size: 1.04rem;
    color: var(--navy);
    break-inside: avoid;
  }}

  /* Print / PDF Rules */
  @page {{
    size: A4 portrait;
    margin: 12mm 12mm 14mm 12mm;
  }}

  @media print {{
    body {{ background: #ffffff !important; font-size: 10.2pt; line-height: 1.62; }}
    .layout-shell {{ display: block; max-width: 100%; padding: 0; margin: 0; }}
    .toc-sidebar {{ display: none !important; }}
    .monograph {{
      border: none;
      box-shadow: none;
      padding: 0;
      border-radius: 0;
    }}
    .cover-hero {{ padding: 28px 30px; margin-bottom: 22px; break-inside: avoid; }}
    .cover-hero h1 {{ font-size: 20pt; }}
    .chapter {{ margin-top: 24px; padding-top: 16px; }}
    h2 {{ font-size: 14.5pt; break-after: avoid; }}
    h3 {{ font-size: 11.5pt; break-after: avoid; }}
    .figure-card {{ margin: 14px 0 18px; padding: 9px; break-inside: avoid; page-break-inside: avoid; }}
    .airport-dossier {{ break-inside: avoid; page-break-inside: avoid; margin: 12px 0; padding: 13px 15px; }}
    .callout, .causal-grid, .two-col-cards {{ break-inside: avoid; page-break-inside: avoid; }}
    .causal-grid {{ grid-template-columns: repeat(5, 1fr); gap: 6px; }}
    .dossier-tri-grid {{ grid-template-columns: repeat(3, 1fr); gap: 8px; }}
    table.report-table {{ font-size: 7.8pt; }}
    .report-table th, .report-table td {{ padding: 5px 6px; }}
  }}
</style>
</head>
<body>

<div class="layout-shell">
  <!-- Left Navigation Sidebar (Screen Only) -->
  <nav class="toc-sidebar">
    <div class="toc-title">全报告总目录（一册通览）</div>
    <ul class="toc-list">
      <li><a href="#sec-exec">核心命题与五层因果总纲</a></li>
      <li><a href="#sec-ch1">第一篇 纵向复盘与三大统计幻觉</a></li>
      <li><a class="toc-sub" href="#sec-ch1-social">· 社媒痛点与航司并班算法</a></li>
      <li><a href="#sec-ch2">第二篇 空间马太效应与基尼系数</a></li>
      <li><a class="toc-sub" href="#sec-ch2-fiscal">· 为什么？土地财政与禁补令</a></li>
      <li><a href="#sec-ch3">第三篇 机型垄断与宽体机荒精算</a></li>
      <li><a class="toc-sub" href="#sec-ch3-a321">· 为什么737/320统治与窄代宽？</a></li>
      <li><a href="#sec-ch4">第四篇 28机场换血账本与PVG解剖</a></li>
      <li><a class="toc-sub" href="#sec-ch4-pvg">· 浦东745条记录腾笼换鸟深剖</a></li>
      <li><a href="#sec-ch5">第五篇 9大航司洗牌与俄领空博弈</a></li>
      <li><a class="toc-sub" href="#sec-ch5-airspace">· 绕飞成本螺旋与89组中方接盘</a></li>
      <li><a href="#sec-ch6">第六篇 国际四极撕裂与港澳台断裂</a></li>
      <li><a class="toc-sub" href="#sec-ch6-tw">· 为什么香港坚挺而台湾暴跌62%？</a></li>
      <li><a href="#sec-ch7">第七篇 3.5小时高铁生死阈值模型</a></li>
      <li><a href="#sec-ch8">第八篇 一二三线26+机场逐座解剖</a></li>
      <li><a class="toc-sub" href="#sec-ch8-18">· 18座核心一线与二线逐一深剖</a></li>
      <li><a class="toc-sub" href="#sec-ch8-tier3">· 8类三线口岸与支线众生相深剖</a></li>
      <li><a href="#sec-ch9">第九篇 四大铁律与四方破局路线图</a></li>
      <li><a href="#sec-ch10">第十篇 到底有多少真·国际机场？</a></li>
      <li><a class="toc-sub" href="#sec-ch10-why">· 79座挂牌对齐与江苏/内蒙奇观</a></li>
      <li><a href="#sec-ch11">第十一篇 全球4,038机场中欧对标</a></li>
      <li><a href="#sec-app">附录：36航班·28机场·86口岸总表</a></li>
    </ul>
  </nav>

  <!-- Main Document Body -->
  <main class="monograph">

    <!-- Cover Hero -->
    <header class="cover-hero" id="sec-exec">
      <div class="cover-kicker">THE FOLDING OF THE SKY · 2019–2026 中国内地民航空间经济地理旗舰专著 V3.0</div>
      <h1>天空的折叠：告别土地财政泡沫，步入硬约束纪元<br/>2019 vs 2026 中国内地民航“机场 × 航司 × 航线 × 机型 × 全球坐标”全维度深度研究总报告</h1>
      <p class="cover-subtitle">
        <strong>天上的航线，是地上资本、地方财政、产业出海、地缘政治与高铁版图最诚实的 X 光片。</strong>
        本专著围绕四大时代核心命题——<strong>① 15.29 亿客流新高下的“体感折叠悖论”；② 276 座机场 79 座挂牌国际 vs 25 座真枢纽的“名实棘轮错位”；③ 全球 4,038 座机场标尺下的“大陆型超巨国 vs 欧洲申根幻觉”；④ 俄领空 90.1% 中欧垄断与向“全球南方”的空中大转向</strong>——将 10,142 条历史时刻比对库、8,160 条机型记录、4,038 座全球机场同源库与 13 张高清大图融为一体，完成从微观航班号到宏观国家战略的闭环解剖。
      </p>
      <div class="cover-meta-grid">
        <div class="meta-item">
          <div class="num">4,038 座全球机场</div>
          <div class="lbl">同源横评中欧美日韩 · 实证中欧直飞中方占 90.1%</div>
        </div>
        <div class="meta-item">
          <div class="num">276 → 79 / 71 / 25</div>
          <div class="lbl">全国现役 · 挂牌国际79 · 实飞外客71 · 真枢纽25</div>
        </div>
        <div class="meta-item">
          <div class="num">0.386 → 0.550</div>
          <div class="lbl">外航驻场基尼系数狂飙（3+7+N 禁补令重塑马太效应）</div>
        </div>
        <div class="meta-item">
          <div class="num">3.5 小时生死线</div>
          <div class="lbl">≤1,200km 高铁绞杀 vs ≥2,500km 边疆蓝海爆发</div>
        </div>
      </div>
    </header>

    <!-- Executive Thesis & 5-Layer Causal Architecture -->
    <section>
      <div class="callout verdict-box">
        <div class="callout-title">全篇核心论断（一针见血看懂七年巨变）</div>
        <p style="margin-bottom:0">
          2019 年到 2026 年，中国民航发生的不是“疫情冲击后的简单恢复或全面倒退”，而是一场<strong>不可逆的结构性大清算与空间大挪移</strong>。2019 年那种“二线省会靠市长财政支票直飞纽约巴黎、三线地级市靠包机补贴塞满国际航站楼、省会之间四五百公里短途互飞”的景象，本质上是<strong>土地财政鼎盛期与宽体机扩张潮共同吹出的非市场化泡沫</strong>。到了 2026 年，随着<strong>五道刚性物理与制度约束</strong>同时收紧，全行业运力向“一线超级门户、2,000公里外边疆长航距、免签与全球南方走廊、以及 B737/A320/A321neo 高效单通道窄体机”发生了剧烈坍缩。
        </p>
      </div>

      <h3>贯穿全报告的“五层因果传导链”（为什么一切会变成今天这样？）</h3>
      <div class="causal-grid">
        <div class="causal-step">
          <div class="st-num">第一层 · 财政与制度底座</div>
          <div class="st-head">土地财政退潮 + “3+7+N”禁补令</div>
          <div>地方化债终结了二三线每班几十万的国际航线补贴；2024–2026 民航局严禁非国际枢纽政府补贴国际线，洲际泡沫瞬间出清。</div>
        </div>
        <div class="causal-step">
          <div class="st-num">第二层 · 地缘与领空物理</div>
          <div class="st-head">俄领空不对称墙 + 对等航权锁死</div>
          <div>欧美航司禁飞俄领空多飞2–3h亏损撤退（中方份额飙至70.4%）；中美受对等配额锁定在29%；免签与产业出海将客流推向中亚中东韩新马。</div>
        </div>
        <div class="causal-step">
          <div class="st-num">第三层 · 地面交通降维打击</div>
          <div class="st-head">350km/h 高铁击穿 1,200km</div>
          <div>八纵八横成网将高铁3.5h杀伤圈从800km推至1,200km，抽干中部米字枢纽短途商务客，逼迫民航运力“西进新疆、北上冰雪”。</div>
        </div>
        <div class="causal-step">
          <div class="st-num">第四层 · 机队供应链硬约束</div>
          <div class="st-head">宽体机7年冻结 + A321neo窄代宽</div>
          <div>A380清零、A330老化、波音停交致宽体机卡在490架并全数回抽一线；A321neo(+230架)省油30%全面替代亚洲线宽体机。</div>
        </div>
        <div class="causal-step">
          <div class="st-num">第五层 · 航司微观行为变化</div>
          <div class="st-head">从抢份额转向保利润与合并航班</div>
          <div>经历千亿巨亏与差旅降标后，航司宁可临近“并班取消”推高客座率(87%+)也不硬飞亏本班次，直接酿成旅客端的焦虑体感。</div>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 1 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch1">
      <span class="chapter-num">CHAPTER 01 · 纵向周期与统计解剖</span>
      <h2>第一篇 纵向七年复盘（2019 → 2026）：为什么统计大盘创新高，而真实体感在收缩？</h2>

      <p>
        把时间轴拉长看，2019 至 2026 年中国民航走过了四个阶段：<strong>① 2019 年粗放巅峰期</strong>（机场吞吐量 13.52 亿人次，二三线补贴开线狂欢）；<strong>② 2020–2022 年冰封与宽体转内销期</strong>（南航 5 架 A380 退役拆解，宽体机挤进国内干线）；<strong>③ 2023–2024 年不对称修复与政策急转弯期</strong>（国内率先超 2019，但 2024 年 8 月《关于推进国际航空枢纽建设的指导意见》确立“3+7+N”并叫停非枢纽补贴，同年 10–11 月汉莎、英航、维珍、北欧、波兰航空掀起停飞中国潮）；<strong>④ 2025–2026 年高位平台与格局固化期</strong>——2025 年全国机场吞吐量创下 15.29 亿人次新高，但据交通运输部《2026 年 11 月份主要生产指标统计》，<strong>2026 年 1–11 月全国民航客运量累计 7.166 亿人次，同比仅微增 <code>+1.0%</code>（国内仅 <code>+0.6%</code>，国际 <code>+4.4%</code>）</strong>，全行业正式步入低速存量博弈期。
      </p>

      <div class="figure-card">
        <img src="{figs['fig01']}" alt="图1：16项核心指标双向剪刀差" />
        <div class="figure-caption">
          <strong>图 1 | 宏观繁荣与微观收缩的真相：</strong>绿柱代表拉高官方统计公报总量的扩张项（全货机+162%、远程国内线+72%、国内计划时刻+36%）；红柱代表直接决定中东部商务客、出境游客与二三线居民日常体感的收缩项（中美-71%、非3+7二线洲际-49%、双流-40%、外航-34%、首都-26%、全国机场真实国际客流-11.6%）。
        </div>
      </div>

      <h3>深入追问：为什么官方报道总说“全面超越2019”，普通人却完全感受不到？</h3>
      <p>
        这不是谁在造假，而是<strong>统计口径的“三大结构错位”</strong>掩盖了真实的利益再分配：
      </p>
      <ol>
        <li>
          <strong>第一重错位：“客货混算”——跨境电商全货机暴涨掩盖了国际客机缺口。</strong>
          在民航局 2026/27 冬春航季计划中，国际航班总量达每周 21,812 班，表面上比 2019/20 冬春（20,198 班）高出 8.0%。但拆开客货账本一看：<strong>国际全货运航班从每周 1,968 班暴涨至 5,158 班（<code>+162.1%</code>）</strong>！原因恰恰是因为中美客机砍掉了 70%，客机肚子里的“腹舱货运运力”断崖消失，而 Temu、SHEIN、TikTok Shop 跨境电商小包恰在此时井喷，逼得中外货运航司昼夜满飞 <code>B777F / B747-8F</code> 全货机。反观真正拉人的<strong>国际客运计划航班（16,654 班/周）仍比 2019 年（18,230 班/周）少 <code>-8.6%</code></strong>；按全国机场国际旅客吞吐量（中外航司全口径）测算，2026 全年约 1.232 亿人次，<strong>比 2019 年（1.394 亿）整整少了 1,615 万人次（<code>-11.6%</code>）</strong>！
        </li>
        <li>
          <strong>第二重错位：“中外混算”——中方航司的增长建立在外航撤退的废墟上。</strong>
          《民航行业发展统计公报》只统计中国本土航司承运量——2026 年中方航司国际客运量预计达 8,320 万人次，比 2019 年（7,425 万）增长 <code>+12.0%</code>。但这是因为中方航司在国际市场上的承运份额从 2019 年的 <strong><code>58.9%</code> 飙升到了 <code>70.4%</code>（+11.5 个百分点）</strong>，而<strong>外国航司在华运力相比 2019 年萎缩了 <code>-34.2%</code></strong>。对于乘客而言，外航撤退意味着竞争减少、时刻选择变窄、联盟中转衔接断裂。
        </li>
        <li>
          <strong>第三重错位：“场增线不增”与“一市两场视觉稀释”。</strong>
          7 年间中国内地运输机场从 238 座增至 273 座（净增 35 座新建/支线机场），但我国航司定期航线总数却从 5,521 条微降至约 5,510 条！说明大量新增时刻被用来连接西部边疆支线与核心枢纽，而传统省会间的直飞频次反而被削减。同时，北京首都单场客流减少 2,580 万（<code>-25.8%</code>）、成都双流减少 2,256 万（<code>-40.4%</code>），常年出入这两座老牌商务机场的旅客，肉眼看到的自然是冷清了三四成的候机大厅。
        </li>
      </ol>

      <div class="callout why-box" id="sec-ch1-social">
        <div class="callout-title">深挖社交媒体（小红书/知乎/飞客茶馆）头号痛点：为什么 2025–2026 总是遇到“航班临近取消合并”和“淡季白菜价、旺季天价”？</div>
        <p>
          翻开小红书与飞客茶馆（Flyertea），高频吐槽集中在<em>“提前买好的航班临飞前几天通知取消，被合并到前后几小时另一班”</em>以及<em>“平时机票二三百比高铁便宜，一到五一国庆春节直接飙上全价”</em>。其背后的经济学本质是<strong>航司资产负债表危机与公商务客群塌方</strong>：
        </p>
        <ul style="margin-bottom:0">
          <li><strong>公商务高溢价底座松动：</strong>2019 年民航盈利的压舱石是金融、互联网大厂、外企与房地产高管“不看价格、只看时刻、常买两舱或临近全价经济舱”的刚性差旅。2024–2026 年企业普遍降本增效、差旅标准严控（规定 1,000km 内必须坐高铁、禁买公务舱、线上视频会议替代当日往返），导致平淡季高收益商务客大幅萎缩。</li>
          <li><strong>航司收益管理算法的防御性转向：</strong>2020–2023 年三大航累计亏损超千亿元，资产负债率一度逼近 85%–90%。国资考核严令“扭亏增效、严控飞一班亏一班的现金流出血”。于是航司在换季排班时先占住全部时刻池（所以夏秋国内计划时刻高达 9.74 万班，+35.7%），但在起飞前 7–14 天一旦系统监测到上午 9 点和 10 点两班上座率均不足 55%，<strong>算法会果断砍掉一班、把两班旅客塞进同一架飞机，把单班客座率硬拉到 85%+ 以上以覆盖变动成本</strong>；而在节假日私家旅游集中爆发时，则瞬间锁死低舱位赚取超额现金流。这就是“统计客座率高达 87.8%，旅客出行确定性却不如 2019”的微观真相。</li>
        </ul>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 2 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch2">
      <span class="chapter-num">CHAPTER 02 · 横向空间不平等与政治经济学</span>
      <h2>第二篇 横向马太效应：为什么总客流没有垄断，国际航线与外航却向一线剧烈坍缩？</h2>

      <p>
        把同城双机场合并（沪、京、蓉各计为一城），对 25 座代表性一二三线样本城市计算 2019 与 2026 年的<strong>洛伦兹曲线（Lorenz Curve）</strong>与<strong>基尼系数（Gini Coefficient）</strong>，我们捕捉到了中国民航空间结构最深刻的一次撕裂：
      </p>

      <div class="formula-box">
        Gini 集中度测度：&nbsp; G = [ 2 · &Sigma;(i · y<sub>i</sub>) ] / [ n · &Sigma; y<sub>i</sub> ] &minus; (n + 1) / n &nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;
        外航驻场 Gini：<strong>0.3860 (2019) &rarr; 0.5501 (2026, +42.5% 跃迁！)</strong>
      </div>

      <div class="figure-card">
        <img src="{figs['fig02']}" alt="图2：25城洛伦兹曲线与基尼系数跃迁" />
        <div class="figure-caption">
          <strong>图 2 | 空间极化铁证：</strong>图2A中，2026年的国际航线对（青实线）与外航驻场（红实线）洛伦兹曲线较2019年虚线显著向右下方凹陷，底部60%的二三线城市合计仅占12.4%的国际航线资源；图2B显示，总旅客吞吐量基尼系数仅从0.362微升至0.385，但外航驻场基尼系数从0.386狂飙至0.550，国际宽体机航线基尼系数更是高达0.734（前四城CR4垄断72.4%）。
        </div>
      </div>

      <div class="figure-card">
        <img src="{figs['fig03']}" alt="图3：一二三线梯队国际航线对与宽体机断崖坍缩" />
        <div class="figure-caption">
          <strong>图 3 | 一、二、三线阶梯式断崖坍缩：</strong>基于 28 座机场 10,142 条全量档案实测。2019 年二线 15 场的国际/港澳台“航司×航点”对数（759对）曾高于一线 6 场（709对）；到 2026 年，一线仅微调 -11.7%，二线腰斩 -41.6%（其中宽体机对数暴跌 -62.9%），三线地级口岸跌 -58.8%，三线次级省会（合肥/南昌）更是暴跌 -82.9%、宽体机 100% 清零。
        </div>
      </div>

      <h3 id="sec-ch2-fiscal">深层追问：为什么二三线城市的国际航线会像多米诺骨牌一样崩塌？</h3>
      <p>
        要理解图 2 和图 3 的断崖，必须刺破一个行业窗户纸：<strong>2019 年中国二三线城市的国际航线繁荣，从头到尾就不是商业自发均衡的结果，而是“土地财政锦标赛”催生的人造景观。</strong>
      </p>
      <div class="two-col-cards">
        <div class="mini-card">
          <h4>1. 一班洲际宽体机的残酷盈亏账本</h4>
          <p style="margin-bottom:0">
            用一架 290 座的波音 <code>B787-9</code> 执飞“某中部省会 ⇄ 洛杉矶/法兰克福”，往返 24 小时航程仅燃油、起降、航路、机组与折旧成本就高达 <strong>160万–220万元人民币</strong>。在全球民航经济学中，远程洲际线盈利的唯一法则是<strong>“前舱养后舱”</strong>——占座位总数 10%–15% 的公务舱（往返票价 3万–5万元）必须保持 70% 以上高付费上座率，才能贡献全机 50% 以上的营收；如果全靠后舱 4,000 元往返的经济舱旅游散客，哪怕客座率飞到 95% 也是飞一班巨亏 60 万–90 万元！除了北上广深及少数跨国制造大城，广大内陆省会根本没有每天几十名自掏腰包买 4 万元公务舱的跨国高管客流。
          </p>
        </div>
        <div class="mini-card">
          <h4>2. 从“市长支票簿狂欢”到“禁补令+化债急刹车”</h4>
          <p style="margin-bottom:0">
            2015–2019 年地方卖地收入充裕，各二线城市把“直飞纽约/伦敦/巴黎”当作招商引资名片，纷纷开出<strong>洲际线每往返班补贴 50万–100万元（一条周3班航线一年财政补贴高达 1亿–1.5亿元！）、东南亚/日韩旅游包机每班补贴 8万–20万元</strong>的天价账单。航司拿了政府保底利润，自然把宽体机派往二线“薅补贴”。<br/>
            到了 2024–2026 年，一方面地方财政化债收紧再也拿不出每年数亿航线补贴；另一方面民航局与发改委联合印发<strong>《关于推进国际航空枢纽建设的指导意见》</strong>，明确<strong>“连接除国际枢纽机场外其他机场的国际航线，地方政府不得安排航线补贴”</strong>。补贴水龙头一拧死，缺乏内生两舱商务客的二三线国际线立刻遵循市场引力，坍缩回北上广深蓉核心门户。
          </p>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 3 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch3">
      <span class="chapter-num">CHAPTER 03 · 机队工程与机型垄断经济学</span>
      <h2>第三篇 物理底座解剖：为什么停机坪几乎被 B737 与 A320 彻底垄断？</h2>

      <p>
        我们在 OpenFlights 全球航线库中提取了中国内地机场始发的全部 <strong>8,160 条带有精确机型代码（<code>Equipment</code>）的商业航线</strong>，并与 2019–2026 中国民航全行业在册客机账本（约 4,284 架客机）做交叉映射：
      </p>

      <div class="figure-card">
        <img src="{figs['fig04']}" alt="图4：18座机场客运机型基因谱与10大机型谱系净增减" />
        <div class="figure-caption">
          <strong>图 4 | 窄体机统治天空的物理图景：</strong>图4A实测显示，除首都(宽体26%)、浦东(25%)、白云(16%)外，所有二线机场窄体机执飞航线占比高达 87%–97%（三线口岸更达 91.6%，宽体仅 0.9%），且清晰分化为“波音737基地堡垒（厦/乌/昆/汉/郑/青）”与“空客A320基地堡垒（沪/蓉/渝/西/长/宁）”；图4B揭示了 2019→2026 的机队底层巨变：A380 清零、A330 净减 26 架、波音宽体停滞，而 A321neo 暴增 +230 架、国产 C909 增 +167 架、C919 增 +49 架。
        </div>
      </div>

      <h3 id="sec-ch3-a321">三层硬核追问：为什么宽体机越来越难坐到，甚至连中程国际线都换成了单通道窄体机？</h3>
      <ul>
        <li>
          <strong>第一，中国正处于严峻的“2020–2028 宽体机交付空窗期”：</strong>
          2019 年底中国民航宽体客机约 452 架，到 2026 年依然卡在约 <strong>477–490 架（仅占全部客机的 11.4%）</strong>，7 年几无净增长！南航 5 架 506 座 <code>A380</code> 于 2022 年底彻底退役拆解；曾占国内宽体机半壁江山的 252 架 <code>A330</code> 因步入 15–20 年老龄期开始成批退租退役（净减 26 架）；波音 <code>B787 / B777</code> 因中美贸易摩擦与品控危机多年冻结对华交付且 <code>B777X</code> 跳票至 2027 年后。唯一成规模交付的只有 51 架 <code>A350-900</code>。偏偏 2024–2026 年欧洲外航大撤退，中方航司必须把手里每一架宝贵的 <code>A350 / B777-300ER / B787-9</code> 全部抽调回北上广深蓉去顶替外航留下的欧洲、中东和拉美超远程干线（如深圳—墨西哥城 14,147km <code>CZ8031</code>），二线城市和普通国内干线自然“一宽难求”。
        </li>
        <li>
          <strong>第二，<code>A321neo</code> 掀起了改写亚洲航网的“窄代宽（Narrowbody-for-Widebody）”成本革命：</strong>
          为什么 2019 年飞新加坡、吉隆坡、曼谷、首尔、东京、阿拉木图经常能坐到双通道的 <code>A330</code>，2026 年却变成了清一色单通道窄体机？看图 4B 最长的那根绿柱——<strong>中国航司的 <code>A321neo / ACF</code> 从 55 架暴增了 <code>+230 架</code> 达到 285 架！</strong> 一架高密度两舱布局的 <code>A321neo</code> 可装 200–235 人，满载航程超过 5,500 公里（足以覆盖从中国沿海飞往整个东南亚、东北亚、中亚甚至南亚），座位数只比老款 <code>A330-200</code>（240–260座）少 10%，但<strong>每小时耗油量从 A330 的约 5.6 吨骤降至 2.8–3.0 吨，加上更低的机场起降费与机组配置，单班总运营成本直接砍掉 32%–38%！</strong> 在票价内卷的 2026 年，用 <code>A321neo</code> 或 <code>B737 MAX 8</code> 飞 4–6 小时国际线是航司保住利润率的救命稻草。
        </li>
        <li>
          <strong>第三，国产 <code>C919</code> 与 <code>C909</code> 的精准生态位分工：</strong>
          截至 2026 年底，三大航合计约 <strong>49 架 <code>C919</code></strong>（158–164 座）之所以高度集中在虹桥、首都、白云、天府、长沙、厦门、西安等核心快线（如 <code>MU9191</code>、<code>CA1831</code>、<code>CZ3813</code>），是因为初期需依托三大航最强主基地机务保障体系跑出高日利用率与高票价公商务口碑；而 <strong>188 架 90 座级 <code>C909（原 ARJ21）</code></strong>（占全国支线机队近 70%）则彻底解决了新疆、内蒙、黑龙江边疆三四线机场过去“派 180 座 B737 装不满必亏、不飞又断联”的死结，成为三线边疆唯一能打破 737/320 垄断的机型。
        </li>
      </ul>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 4 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch4">
      <span class="chapter-num">CHAPTER 04 · 全量航点换血账本与上海浦东 PVG 解剖</span>
      <h2>第四篇 28 座机场国际航点“消亡·留存·新生”全量图谱与上海浦东 745 条记录深剖</h2>

      <p>
        如果只看“某机场 2019 有多少国际航点、2026 有多少国际航点”的净差值，会漏掉最核心的<strong>“大换血（Turnover）”</strong>过程。我们对 28 座机场 2019-12 与 2026-12 的每一座海外及港澳台通航城市做精确集合运算，拆解出<strong>消亡数（红）</strong>、<strong>留存数（蓝）</strong>与<strong>2026全新开辟数（绿）</strong>：
      </p>

      <div class="figure-card">
        <img src="{figs['fig05']}" alt="图5：28座机场国际港澳台航点消亡留存新生图谱" />
        <div class="figure-caption">
          <strong>图 5 | 28 座机场国际航点“生死换血账本”：</strong>头部一线枢纽与乌鲁木齐呈现“大死大生”的战略重构（如广州白云亡25城、新开31城实现总航点91→97逆势净增；乌鲁木齐亡12城、新开14城实现18→20扩张）；而中下部的南京(-28/新8)、长沙(-27/新6)、天津(-27/新4)、青岛(-21/新7)、宁波(-17/新5)、无锡(-12/新3)、合肥(-17/新2)、南昌(-17/新2)则呈现“大面积消亡且几乎无新生”的单向枯竭。
        </div>
      </div>

      <h3 id="sec-ch4-pvg">显微镜解剖：上海浦东（PVG）745 条全量记录——到底丢了什么、长出了什么、为什么？</h3>
      <p>
        作为中国国际客流第一大门户，上海浦东在 2019-12-30 与 2026-12-21 两期档案中共涉及 <strong>745 条“航司 × 航点”记录</strong>（外航总数 <code>62 → 56 家</code>，国际/地区航点 <code>124 → 108 个</code>，但上海两场通航国家创下 <strong>53 国</strong> 历史新高，浦东中转率从 <code>12.0%</code> 跃升至 <strong><code>16.2%+</code></strong>）：
      </p>

      <div class="figure-card">
        <img src="{figs['fig07']}" alt="图7：上海浦东PVG区域腾挪与中外航司接盘实录" />
        <div class="figure-caption">
          <strong>图 7 | 上海浦东（PVG）的“腾笼换鸟”全景：</strong>左侧死掉的是 14 座日本三四线地方机场、13 个东南亚低价海岛/缅柬航点、6 座美东/美中西部大城与 6 家以上欧美澳老牌外航；右侧长出来的是中东与北非（+5城）、中亚高加索与俄远东（+8城）、欧洲新支点（+7城）、南美超远程通道（+2城）以及东航/吉祥对退出外航航点的全面接管。
        </div>
      </div>

      <ul>
        <li>
          <strong>为什么浦东一口气消失了 14 座日本三四线小城（旭川、花卷、茨城、鹿儿岛、小松、松山、长崎、新潟、冈山、佐贺、静冈、高松、富山、米子）？</strong>
          三重深层原因：① 2019 年日本地方县政府为招揽中国团队游提供了大量机场着陆费减免与包机补贴，如今团队游萎缩为自由行，客流高度向东京/大阪/福冈三大都市圈集中；② 日本地方小机场严重缺乏地面保障人手（日本民航地勤老龄化危机导致多座地方机场无力接待国际航班）；③ 2025 末至 2026 年受中日双边关系与出行预警冲击，航司优先砍掉抗风险能力最弱的日本支线点。
        </li>
        <li>
          <strong>为什么长滩岛（2019年4家航司飞）、仰光、曼德勒、暹粒、西哈努克港、芭提雅、芽庄消失，而马来西亚槟城却引来 4 家航司（东航/吉祥/山航/春秋）同时哄抢？</strong>
          这精准映射了<strong>“旅游安全信任危机 vs 半导体产业链出海”</strong>：缅北、柬埔寨及菲律宾部分岛屿受电诈安全舆论与双边摩擦重创，低端跟团海岛游塌方；而<strong>槟城</strong>既是中马互免签证热门华人文化旅游地，更是<strong>全球封测与半导体电子供应链转移的核心重镇</strong>，长三角芯片与电子工程师差旅需求暴增！
        </li>
        <li>
          <strong>为什么北美少了芝加哥、纽瓦克、亚特兰大、波士顿、蒙特利尔 6 城，却开出了地球最远的“浦东—奥克兰—布宜诺斯艾利斯（东航每周4班）”和利雅得、阿尔及尔、喀山、阿拉木图？</strong>
          因为中美航权配额被锁死在 2019 的三成，且美方航司无法飞越俄领空导致美东直飞上海物理不经济；而中国新能源汽车、锂矿资源开发、基建与光伏企业正在<strong>南美（阿根廷/智利锂三角）、中东（沙特2030愿景）、北非（阿尔及利亚/摩洛哥汽车组装）与中亚</strong>全面铺开——<strong>航线永远跟着国家的贸易顺差和资本流向走</strong>。
        </li>
      </ul>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 5 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch5">
      <span class="chapter-num">CHAPTER 05 · 航司生态位洗牌与领空博弈</span>
      <h2>第五篇 9 大航司阵营“非一线大逃杀”与俄罗斯领空不对称成本墙</h2>

      <p>
        我们将全库上百家国内外航空公司划分为 <strong>9 大商业生态位</strong>，对比它们在全部 28 座机场及非一线（22 座二三线机场）的国际航线留存率，并追踪全库 <strong>89 组“外航撤退、中方接盘”</strong> 的真实城市对：
      </p>

      <div class="figure-card">
        <img src="{figs['fig06']}" alt="图6：9大航司生态位兴衰与个体航司净增减榜" />
        <div class="figure-caption">
          <strong>图 6 | 航司生态位洗牌铁证：</strong>图6A中，欧美澳传统全服务外航在非一线城市从 11 条跌至 0 条（-100.0% 彻底团灭），亚洲传统全服务外航在非一线暴跌 -77.7%；唯独中东/非洲/土耳其外航逆势大涨 +28.1%（非一线 +33.3%），俄/中亚陆权外航在非一线零流失。图6B个体榜中，南航(+12)、巴迪航空(+12)、九元(+9)、深航(+8)领跑扩张，而二三线包机代表祥鹏航空(27→3, -89%)、狮航(21→0)剧烈退潮。
        </div>
      </div>

      <h3 id="sec-ch5-airspace">深度拆解：为什么欧洲老牌外航拼不过中国航司，而中东外航却成了最大赢家？</h3>
      <ol>
        <li>
          <strong>俄罗斯领空物理几何学与“四重死亡螺旋”：</strong>
          从伦敦、巴黎、法兰克福、哥本哈根或赫尔辛基飞往北京、上海，地球球面最短的<strong>大圆航线（Great Circle Route）</strong>恰恰横穿俄罗斯西伯利亚腹地。2022 年俄乌冲突后欧盟与俄罗斯互关领空，汉莎（停飞北京首都 <code>LH722</code>、南京 <code>LH780</code>）、英航（停飞北京大兴 <code>BA88</code>）、维珍（停飞上海 <code>VS250</code>）、北欧航空（停飞上海 <code>SK997</code>）、波兰航空（停飞北京 <code>LO91</code>）、芬兰航空被迫南绕土耳其、黑海、高加索与中亚走廊：
          <ul>
            <li><em>成本第 1 刀（航油）</em>：单程航时拉长 2 至 3.5 小时，一架 B777/A350 往返多烧 <strong>20–30 吨航空煤油</strong>（每班直接增加成本 15万–22万元）；</li>
            <li><em>成本第 2 刀（机组）</em>：飞行超时跨越欧盟执勤红线，每班必须从 2 套机组加配到 3–4 名扩编飞行员；</li>
            <li><em>成本第 3 刀（周转率）</em>：原本一架欧洲宽体机 24 小时可完成一趟中欧往返闭环，绕飞后无法当日折返，<strong>飞机资产利用率暴跌 20%+</strong>（不如调去飞一趟 7 小时赚暴利的伦敦—纽约北大西洋线！）；</li>
            <li><em>需求第 4 刀（竞争力丧失）</em>：中国国航、东航、南航、吉祥、海航依然合法直穿俄罗斯领空——<strong>同样飞伦敦到上海，东航 <code>MU551</code> 少飞 2.5 小时、票价还便宜 25%</strong>，欧洲外航彻底丧失商业招架之力，只能弃子撤退，从而在全库留下了 <strong>89 组“外航退、中方顶”</strong>（如哥本哈根北欧退→东航新开、苏黎世瑞航退→东航接手、赫尔辛基芬航退→吉祥独飞、大兴伦敦英航退→南航独飞）。</li>
          </ul>
        </li>
        <li>
          <strong>中东三大航（阿联酋/卡塔尔/沙特）与海湾航空的“超级中转套利”：</strong>
          图 6A 中唯一全面正增长的外航阵营就是<strong>中东/非洲/土耳其外航（<code>+28.1%</code>）</strong>。当中国二线城市（如成都、重庆、杭州、长沙、厦门）直飞欧美变难、中美直飞仅剩三成时，<strong>迪拜（DXB）、多哈（DOH）、伊斯坦布尔（IST）、开罗（CAI）</strong>恰好位于亚、欧、非、拉美十字路口，既不绕飞、又对华免签、且拥有全球最密集的第六航权宽体中转网，顺理成章接走了原属欧美外航与二线直飞的高端中转客流！
        </li>
        <li>
          <strong>为什么三大航里唯独南航（<code>+12</code>）与大湾区九元（<code>+9</code>）/深航（<code>+8</code>）国际航点逆势净增？</strong>
          因为国航主盘在欧美政商（受中美限额冲击最重），东航主盘曾高度倚重日本地方线（2026 砍掉 14 城）；唯独<strong>南航坐拥“广州白云（面向东盟/中东/澳新/非洲）+ 乌鲁木齐（面向中亚/高加索）”南北两大免签与一带一路核心风口</strong>，用大窄体 <code>A321neo / B737 MAX</code> 在周边新兴市场实现了低成本高密度扩张！
        </li>
      </ol>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 6 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch6">
      <span class="chapter-num">CHAPTER 06 · 国际四极撕裂与港澳台断裂之谜</span>
      <h2>第六篇 国际 12 大走廊“四极撕裂”与港澳台地区内部断裂真相</h2>

      <div class="figure-card">
        <img src="{figs['fig08']}" alt="图8：国际12大走廊四极撕裂与港澳台内部断裂" />
        <div class="figure-caption">
          <strong>图 8 | 12倍极差的国际版图与港澳台内部分化：</strong>图8A展示从北美(30.4%)、日本(53.5%)到韩国(113.5%)、中东(132.1%)、中亚(385.9%)的极端分化，黄点显示中方航司在英(85%)、澳(84%)、西欧(78%)均占绝对统治地位，唯北美被对等航权锁在51%；图8B首次拆解28样本机场港澳台内部结构：香港线极度坚挺(-6%)，而台北线(-63%)与高雄/台中线(-60%)遭遇断崖式崩塌。
        </div>
      </div>

      <h3 id="sec-ch6-tw">深度揭秘：为什么你会强烈感觉“非一线的港澳台基本没了”？（香港救生艇 vs 台湾断航潮）</h3>
      <p>
        过去很多报告把“港澳台地区航线”打包成一个数字（整体恢复约 80%），让人一头雾水：既然恢复了八成，为什么二三线机场的港澳台国际厅空荡荡的？图 8B 把香港、澳门、台北、高雄/台中拆开后，真相一目了然：
      </p>
      <ul>
        <li>
          <strong>香港线（28 样本机场中 23→22 座通航，航线对仅微降 <code>-6%</code>）：成了内地二三线最后的“国际中转救生艇”！</strong>
          在合肥新桥机场，2026 年唯一仅存的境外航司就是<strong>香港快运（HK Express）</strong>；在无锡、宁波、南京、武汉、长沙，国泰航空与香港快运高频吸纳那些失去本地欧美直飞的二三线旅客，经香港转机飞往美加澳英。正是北上广深等大城市加密香港快线撑住了“港澳台总吞吐量”的八成体面。
        </li>
        <li>
          <strong>台湾线（全国通航大陆城市从 <code>61 城暴跌至 14–15 城</code>，28 样本库台北航线对暴跌 <code>-62.8%</code>、高雄台中暴跌 <code>-60.0%</code>）：才是三线地区航线消失的头号元凶！</strong>
          为什么超过 45 座二三线城市（无锡、常州、温州、烟台、桂林、合肥、南昌、太原、石家庄、兰州、哈尔滨、长沙、昆明、西安、天津等）失去了台湾直航？<strong>表面上是两岸政策审批与赴台游“禁团令”未解，深层还有一层不可逆的产业变迁：</strong>2010–2019 年支撑无锡、昆山/虹桥、东莞/深圳、郑州、重庆、成都、厦门、宁波密集两岸航班的，是数百万台商与电子代工供应链干部；2020–2026 年间，一方面大陆本土供应链替代加速，另一方面部分台资传统制造业向越南、印度、墨西哥分流，叠加大陆居民赴台自由行与团客归零，台湾华航、长荣航空即便在部分已开放的二线航点也因“纯靠台商探亲坐不满飞机”而放弃复飞。
        </li>
      </ul>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 7 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch7">
      <span class="chapter-num">CHAPTER 07 · 国内大棋局与空铁博弈模型</span>
      <h2>第七篇 国内大棋局：26 城吞吐量洗牌、“一市两场”裂变与“3.5小时高铁生死阈值”</h2>

      <div class="figure-card">
        <img src="{figs['fig09']}" alt="图9：26座核心千万级机场吞吐量洗牌与一市两场裂变" />
        <div class="figure-caption">
          <strong>图 9 | 千万级机场7年排位大洗牌：</strong>图9A哑铃图展示广州白云(9,035万)反超上海浦东(8,757万)登顶单场第一，深圳(+30%)、杭州(+30%)、乌鲁木齐(+32.2%)、哈尔滨(+26%)强势跃升，而首都(-25.8%)、双流(-40.4%)因双场分流回落，天津(-13.9%)、大连(-1.4%)、郑州(-0.8%)真实承压；图9B还原城市总航空量：上海(1.39亿)、北京(1.29亿)、成都(0.93亿,+65.6%)三座双场城市包揽全国前三。
        </div>
      </div>

      <div class="figure-card">
        <img src="{figs['fig10']}" alt="图10：国内五大航距迁移与3.5小时高铁生死阈值模型" />
        <div class="figure-caption">
          <strong>图 10 | 空铁博弈的物理铁律：</strong>图10A显示国内 0–500km(-31.2%) 与 500–800km(-13.0%) 航班显著萎缩，运力大举迁往 1,200–2,000km(+35.4%) 与 >2,000km(+71.6%) 远程走廊；图10B对 19 条代表干线拟合出清晰的 S 型 Logistic 生死曲线——最快标杆高铁 3.5–3.8 小时（约 1,000–1,200km）是民航国内线的生死分水岭。
        </div>
      </div>

      <h3>为什么传统“800公里民航护城河”在 2026 年失效，被推远到了 1,200 公里（3.5–3.8 小时高铁）？</h3>
      <p>
        用交通经济学的<strong>“门到门广义旅行时间成本函数（Generalized Door-to-Door Travel Cost）”</strong>一算便知：
      </p>
      <div class="formula-box">
        T<sub>民航门到门</sub> = T<sub>市区往返远郊机场(1.5~2.2h)</sub> + T<sub>提前值机安检候机(1.2h)</sub> + T<sub>空中飞行(1.8h)</sub> + T<sub>滑行取行李与延误风险溢价(0.7h)</sub> &approx; <strong>5.2 ~ 5.9 小时</strong>
      </div>
      <p>
        2019 年以前，许多机场离市区较近且 350km/h 高铁标杆车尚少；到了 2026 年，一方面新建/扩建超级机场越来越远（成都天府距市中心超 50km、北京大兴约 46km、青岛胶东约 40km、兰州中川约 65km），两端地面接驳耗时普遍拉长至 2 小时；另一方面，“八纵八横”主通道全面实现 <strong>350km/h 复兴号高标公交化运行</strong>——<strong>1,000 公里（如南京—北京、武汉—西安提速后、合肥—北京）的高铁站到站时间被压缩进 3.2–3.7 小时，加上市中心高铁站各 35 分钟接驳，门到门总耗时仅 4.3–4.8 小时，不仅比坐飞机快 1 小时、准点率超 98%，而且全程不断网可打开电脑办公！</strong> 这就是为什么图 10B 中，凡是标杆高铁在 3.8 小时以内的航线（成渝、武长、郑西清零，郑京、武西、西成、宁京、合京腰斩逾半）无一幸免（唯一特例是 4.5 小时的京沪线，靠陆家嘴—金融街顶层高频商务客与虹桥零换乘枢纽勉强顶住）；航司被迫把全行业加权平均航距从 <code>1,253 km</code> 硬生生拉长到 <strong><code>1,411 km（+158 km）</code></strong>，全力扑向高铁要坐十几个小时的新疆、东北和琼州海峡对岸的海南。
      </p>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 8 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch8">
      <span class="chapter-num">CHAPTER 08 · 一、二、三线 26+ 座代表机场逐一深度解剖</span>
      <h2>第八篇 从一线超级枢纽到三线地级口岸：逐座拆解“怎么回事 · 为什么 · 怎么理解”</h2>

      <h3 id="sec-ch8-18">一、 18 座核心一线门户与二线枢纽逐座解剖档案（精确到航班号与机型）</h3>
      {dives_18_html}

      <h3 id="sec-ch8-tier3">二、 三线城市、弱省会与支线口岸机场的 4 种真实众生相（补齐全国 230+ 座中小机场全貌）</h3>
      <p>
        除了上述 18 座大中型枢纽，中国内地还有 <strong>230 余座三四线及次级省会机场</strong>。结合 2025–2026 吞吐量公报与我们抓取的实测航线库，它们在“95% 纯 B737/A320（外加边疆 C909）窄体世界”里，分化出了四种截然不同的生存状态：
      </p>

      <div class="two-col-cards">
        <div class="mini-card">
          <h4>类型 A：次级省会“国际归零、沦为纯国内干线站”<br/><span class="muted">代表：合肥新桥 (HFE, 1265万) · 南昌昌北 (KHN, 1194万) · 太原武宿 (1457万) · 石家庄正定 (1201万)</span></h4>
          <p style="margin-bottom:0">
            <strong>怎么回事：</strong>千万级体量看似不小，但国际化遭遇毁灭性出清——实测库中<strong>合肥外航从 9 家跌剩 1 家（仅香港快运 HK Express A320），国际/地区航点 18→3（-83%）</strong>，昔日俄航/乌拉尔航莫斯科与新西伯利亚、曼谷、普吉、巴厘岛、大阪、台北全灭；<strong>南昌外航从 16 家跌剩 1 家（仅泰狮航 B737 飞曼谷廊曼），国际/地区航点 19→3（-84%）</strong>，昔日补贴开出的米兰洲际线及日本/东南亚包机全灭；太原(-1.4%)、呼和浩特(-3.4%)连总客流都在被进京高铁抽血微跌。<br/>
            <strong>为什么与怎么理解：</strong>既不在国家“3+7”门户名单内（受禁补令约束），又处在京沪/京广/京港 3 小时高铁辐射圈内——合肥坐高铁去上海浦东或南京、石家庄太原坐高铁去北京大兴太方便了，国际客源自然被一线彻底抽干，回归为服务本省往返西南、华南、西北长途的纯国内 B737/A320 窄体车站。
          </p>
        </div>

        <div class="mini-card">
          <h4>类型 B：沿海民营强市与侨乡“自带干粮的隐形特种兵”<br/><span class="muted">代表：温州龙湾 (WNZ, 1306万) · 宁波栎社 (NGB, 1613万) · 揭阳潮汕 (SWA, 1023万,+18%) · 泉州晋江 (885万) · 无锡硕放 (1097万)</span></h4>
          <p style="margin-bottom:0">
            <strong>怎么回事：</strong>它们没有省会头衔，却活出了极强的差异化生命力！<strong>温州龙湾</strong>是全国唯一能靠纯市场刚需常态化稳飞<strong>米兰、罗马、马德里三条欧洲宽体机（国航/东航 A330/A350）直飞洲际线</strong>的地级市机场；<strong>揭阳潮汕</strong>在 2025 年暴涨 <code>+18.0%</code> 首次晋级全国第 41 座千万级机场；<strong>泉州晋江</strong>稳守马尼拉/新加坡等东南亚线；<strong>宁波</strong>出入境重返百万级（含布达佩斯新能源包机/正班）；唯<strong>无锡硕放</strong>因紧贴上海虹桥高铁仅 25 分钟，外航从 8 家缩至 2 家（台日新泰大减），改靠顺丰/DHL 货运与国内深圳/成渝线支撑千万体量。<br/>
            <strong>为什么与怎么理解：</strong>几十万在意大利开厂经商的温州华侨、遍布东南亚的数千万潮汕与闽南华侨，提供了<strong>不依赖政府补贴、高粘性、高票价承受力的真实探亲商贸客流</strong>。真刚需永远比市长补贴更抗周期。
          </p>
        </div>

        <div class="mini-card">
          <h4>类型 C：传统旅游与半岛口岸“被高铁与大邻居中双杀失血”<br/><span class="muted">代表：烟台蓬莱 (YNT, 1005万→804万) · 桂林两江 (KWL, 855万→650万)</span></h4>
          <p style="margin-bottom:0">
            <strong>怎么回事：</strong><strong>烟台蓬莱</strong>在 2019 年刚风风光光跨过 1,000 万大关成为千万级机场，2025–2026 却跌回 804 万（萎缩整整 20%！国际港澳台航点 <code>9→3</code>，台北/大阪/东南亚包机消失，仅剩首尔仁川窄体快线与少量货运）；<strong>桂林两江</strong>更是从 855 万滑落至 650 万（萎缩 24%，港澳台归零，仅剩吉隆坡/曼谷/首尔零星窄体线）。<br/>
            <strong>为什么与怎么理解：</strong>烟台被新投运的青岛胶东国际机场（高铁 1 小时直达航站楼地下！）截胡了日韩与远程客流，同时潍烟/青荣高铁切走了省内与进京客源；桂林则因贵广、湘桂高铁成网，珠三角与华中游客全部改坐动车游桂林，加上传统欧美入境山水跟团游恢复远不及免签都市游，成为高铁时代传统旅游支线机场转型的最大警示。
          </p>
        </div>

        <div class="mini-card">
          <h4>类型 D：西部边疆与航文旅“越过省会直连一线”的爆发极<br/><span class="muted">代表：喀什徕宁 (KHG, 206万→535万,+159%) · 阿勒泰雪都 (AAT, 50万→210万,+322%) · 伊宁 · 阿克苏</span></h4>
          <p style="margin-bottom:0">
            <strong>怎么回事：</strong>这是 2026 年全中国增速最恐怖的机场群！喀什吞吐量较 2019 翻了 2.6 倍直奔 500 万+，阿勒泰翻了 4 倍以上。<br/>
            <strong>为什么与怎么理解：</strong>2019 年内地游客去喀什或阿勒泰，几乎必须在乌鲁木齐忍受中转甚至过夜；2024–2026 年在民航局“干支通、全网联”政策与新疆长线游爆发推动下，<strong>北、上、广、深、蓉、西、汉直接派出 A321neo / B737 MAX 越过乌鲁木齐直飞喀什与阿勒泰</strong>，疆内再用国产 <strong><code>C909（ARJ21）</code></strong> 把喀什—伊宁—阿勒泰—库车串成环线。彻底无高铁替代 + 3,500km 超长航距，让边疆支线成了航司眼中最香的增量蓝海。
          </p>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 9 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch9">
      <span class="chapter-num">CHAPTER 09 · 终极认知框架与破局战略</span>
      <h2>第九篇 从里到外总结：统治 2026 中国民航的“四大铁律”与四方破局对策（怎么办）</h2>

      <div class="callout verdict-box">
        <div class="callout-title">统治 2026–2030 中国民航版图的四大底层铁律</div>
        <ol style="margin-bottom:0">
          <li><strong>时效铁律（3.5 小时高铁生死线）：</strong>标杆高铁 3.5 小时（~1,200km）以内民航必败或沦为廉价补充；2,000km 以外及跨海走廊民航必胜。</li>
          <li><strong>机队铁律（宽体归核、窄体称王）：</strong>宽体机零增长与运营高门槛决定了双通道客机只属于北上广深蓉与主基地第六航权（厦航）；二三线谁能用 <code>A321neo / B737 MAX / C909</code> 在 1–5 小时航程内跑出高客座率，谁就能赚钱。</li>
          <li><strong>财政铁律（补贴退潮见真章）：</strong>靠市长财政支票买来的洲际直飞与包机繁荣一触即溃；只有超级都市圈腹地、本土硬科技出海（深圳飞墨西哥、上海飞布达佩斯/利雅得）、本土宽体主基地中转（厦门）或真实侨乡商贸（温州/潮汕/泉州）才具有抗周期生命力。</li>
          <li><strong>地缘铁律（领空即成本，免签即流量）：</strong>俄罗斯领空把中欧线变成了中资航司的保护市场（份额近八成），对等航权锁死了中美线（29%），而免签外交与“全球南方”工业品出海把国际增量彻底搬向了中亚、中东、韩国、新马与拉美。</li>
        </ol>
      </div>

      <h3>针对四大主体的系统破局建议（怎么办？）</h3>
      <ul>
        <li>
          <strong>1. 对民航局与三大全方位门户（京/沪/穗 + 天府）：用“极致丝滑的国内转国际通程体验”替代“昂贵低效的二线直飞”。</strong>
          既然“3+7+N”战略主动收拢了二三线的洲际航线，就必须解决二三线居民经北上广转机时的最大痛点——<strong>跨航司行李不直挂、T1/T2 跨楼折腾、国内转国际衔接时间过长</strong>（否则二线旅客宁可坐香港快运去香港或大韩航空去首尔仁川转机！）。应强制推行三大门户跨航司通程值机一票到底，将最短中转衔接时间（MCT）压缩至 75–90 分钟以内，把浦东、白云、首都/大兴、天府的国际中转率从 15%–18% 推向仁川/樟宜的 35% 水平。
        </li>
        <li>
          <strong>2. 对二线与三线机场：彻底戒除“欧美洲际虚荣症”，按禀赋四路突围。</strong>
          <ul>
            <li><em>边疆区位门户（乌鲁木齐、西安、昆明、哈尔滨、青岛）</em>：发挥窄体机 1–5 小时出境半径优势，无需动用宽体机，把中亚、日韩、东盟、俄远东加密成高收益“空中公交”；</li>
            <li><em>中部米字高铁枢纽（郑州、武汉、长沙、南京、合肥、南昌）</em>：<strong>“客运让短途、货运抢全球、空铁搞联运”</strong>——学习郑州新郑（<code>B747-8F</code> 卢森堡货航）与武汉/鄂州花湖，全力承接跨境电商全货机；同时把机场地下高铁站做成虹桥模式，推行“高铁+机票一票制”与周边地级市高铁站异地值机托运，把高铁从竞争对手变成喂给 2,000km+ 远程航线的免费集客网；</li>
            <li><em>闲置严重的三线国际航站楼</em>：实事求是推动海关边检“潮汐式柔性弹性勤务”或将部分闲置国际指廊动态转换为国内干支混流指廊，止住固定运维失血。</li>
          </ul>
        </li>
        <li>
          <strong>3. 对航空公司：用远程窄体机（<code>A321XLR / C919系列</code>）破局宽体荒，规范“临近并班”重建商旅信任。</strong>
          在 2030 年前宽体机紧缺周期内，用单通道远程窄体机降低开辟二线至中东/中亚/东南亚航线的盈亏平衡座位数（从 250 人降至 150 人即可保本）；同时通过动态机型调配（大改小）替代粗暴的“起飞前三天取消并班”，修复常旅客口碑。
        </li>
        <li>
          <strong>4. 对企业差旅与个人出境旅客的实战策略：</strong>
          二三线居民赴美加欧无需死守本地高价低频航班，<strong>“1–2小时高铁至浦东/白云/深圳 + 中方直穿俄领空欧洲线”</strong>或<strong>“香港快运/国泰经港、大韩经首尔仁川、卡航/阿联酋经多哈迪拜中转”</strong>是目前性价比与时刻稳定性的最优解。
        </li>
      </ul>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 10 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch10">
      <span class="chapter-num">CHAPTER 10 · 全国 276 座机场“国际牌匾 vs 实际国际航线”1:1 终极普查</span>
      <h2>第十篇 中国到底有多少座机场配称“国际机场”？—— 79 座法定挂牌 vs 71 座实飞外国航线的错位账本与制度追问</h2>

      <p>
        在拆解完全国一二三线机场的兴衰后，一个最尖锐、最本质的问题浮出水面：<strong>截至 2026 年底，中国内地 276 座现役颁证民用运输机场（不含港澳台）中，究竟有多少座名字里挂着“国际机场”的金字招牌？究竟有多少座真正在飞国际航线？又有多少座顶着“国际机场”头衔却连一班外国客机都没有？</strong>
        我们对全部 276 座现役运输机场的民航局法定命名批复与 2026 冬春航季中英双语定期航点表进行了逐座 1:1 交叉对齐普查，结果触目惊心。
      </p>

      <div class="callout">
        <div class="callout-title">一锤定音的五个核心统计口径：中国到底有多少座“国际机场”？</div>
        <ul style="margin-bottom:0">
          <li><strong>① 按“法定牌匾”算（名义国际机场）：共 <code>79 座</code></strong>（占全国 276 座运输机场的 <strong>28.6%</strong>；含 78 座民航局法定许可证批复为“××国际机场”+ 1 座对外商业挂牌“苏南硕放国际机场”/许可证登记“无锡硕放机场”）。</li>
          <li><strong>② 按“真有外国定期客运航班”算（实质外国客运机场）：共 <code>71 座</code></strong> = <strong>68 座</strong>名带“国际”的机场 + <strong>3 座</strong>名字不带“国际”的机场（大理凤仪、秦皇岛北戴河、武夷山）。换言之，<strong>79 座挂牌国际机场中，有 11 座（13.9%）在 2026 年连一班飞往外国的定期客运航班都没有！</strong></li>
          <li><strong>③ 按“剔除 1–2 条保牌独苗、具备常态国际网（外国客运 ≥3 城）”算（有效国际机场）：仅 <code>48 座</code></strong>（名带国际 47 座 + 名不带国际的大理/北戴河，若计入政策精品定位的上海虹桥亦仅 49 座）。</li>
          <li><strong>④ 按“真正具备洲际或区域门户辐射力（外国客运 ≥10 城）”算（真·国际枢纽/干线机场）：全国仅 <code>25 座</code></strong>（占全国 276 座机场仅 <strong>9.1%</strong>，还不到挂牌国际机场总数的三分之一！）。</li>
          <li><strong>⑤ 按“广义出入境口岸运行（外国客运 / 港澳台客运 / 国际全货机任一）”算：共 <code>80 座</code></strong>（名带国际 73 座 + 名不带国际 7 座）。</li>
        </ul>
      </div>

      <figure class="figure-card">
        <img src="{figs['fig11']}" alt="图11 全国276座运输机场国际机场挂牌名义与2026实际国际航线1比1对齐普查"/>
        <figcaption class="fig-caption">
          <strong>图 11（全量 276 座普查）：</strong>左上方展示 79 座挂牌“国际机场”的五级成色分化与 7 座“无名有实”口岸；右上方揭示各省“国际机场牌匾通胀榜”（江苏省 9 座运输机场 100% 全挂国际机场牌匾，但 4 座零外国客班、3 座仅 1–2 点独苗）；下方长尾曲线直观呈现头部五强（浦东 97、白云 87、首都 77、大兴 50、深圳 46）与尾部 32 座空心化国际机场的断崖鸿沟。
        </figcaption>
      </figure>

      <h3>一、 精准对齐矩阵：79 座挂牌“国际机场”的五级成色解剖 + 7 座“无名有实”反向奇观</h3>
      <p>把全部 276 座内地机场放进<strong>“法定名字是否带国际 × 2026 实际境外航线成色”</strong>二维矩阵，全国机场裂变为泾渭分明的七大阵营：</p>
      <ul>
        <li>
          <strong>第一阵营（<code>1A</code> 真·国际枢纽与干线门户，外国定期客运 ≥10 城）：仅 <code>25 座</code>（占挂牌总数 31.6%）。</strong>
          包括三大全方位门户复合体（<strong>上海浦东 97 城、广州白云 87 城、北京首都 77 城、北京大兴 50 城</strong>）、核心门户<strong>深圳宝安（46 城）</strong>，西部门户<strong>西安（33）、重庆（30）、成都天府（30）、昆明（28）</strong>，东部沿海及自贸港主力<strong>杭州（28）、海口（25）、厦门（23）、青岛（20）、三亚（17）、南京（15）、福州（12）、天津（12）</strong>，中部与东北边疆龙头<strong>武汉（18）、乌鲁木齐天山（14）、沈阳（13）、郑州（12）、长沙（12）、哈尔滨（12）、贵阳（10）</strong>，以及唯一靠韩国免签徒步入境游跻身十城俱乐部的地级市景区奇迹——<strong>张家界荷花（11 城，清州/大邱/釜山/首尔/务安等韩国航线扎堆）</strong>。
        </li>
        <li>
          <strong>第二阵营（<code>1B</code> 区域常态国际机场，外国客运 3–9 城）：共 <code>22 座</code>（占挂牌总数 27.8%）。</strong>
          分为三类：一是省会与计划单列市基本盘（济南 8、南宁 7、大连 6、兰州 5、宁波 3、太原 3、合肥 3、石家庄 3、拉萨 3）；二是真侨乡与民营外贸强市（<strong>温州龙湾 7 城[含罗马/马德里/米兰洲际宽体！]、苏南硕放 7 城、泉州晋江 4 城、揭阳潮汕 4 城、烟台蓬莱 5 城</strong>）；三是边疆与旅游特色口岸（丽江 5、桂林 5、鄂尔多斯 4、恩施 4、大同 3、宜昌 3、满洲里 3、延吉 3[对韩率超 40%]）。
        </li>
        <li>
          <strong>第三阵营（<code>1C</code> “一线独苗保牌型”挂牌国际机场，仅 1–2 个外国客运点）：多达 <code>21 座</code>（占挂牌总数 26.6%）！</strong>
          除<strong>上海虹桥（<code>SHA</code>，2 外国+3 港澳台）</strong>是国家空域政策刻意限定的“东亚首都圈精品商务快线（东京羽田/首尔金浦）”外，其余 <strong>20 座</strong>全部靠 1–2 条低频窄体机航线勉强维持“国际机场”体面！其中<strong>整整 12 座挂牌国际机场全世界只通 1 个外国城市</strong>：堂堂省会<strong>南昌昌北国际机场</strong>（外国客运仅剩 <code>曼谷廊曼</code> 1 点！）、<strong>呼和浩特</strong>（仅 <code>乌兰巴托</code> 1 点）、<strong>常州奔牛</strong>（仅 <code>万象</code> 1 点+香港）、<strong>盐城南洋</strong>（仅 <code>首尔</code> 1 点）、<strong>牡丹江海浪</strong>（仅 <code>首尔</code> 1 点）、<strong>临沂启阳</strong>（2023.12 刚改名国际机场，仅 <code>曼谷</code> 1 点）、<strong>黄山屯溪 / 琼海博鳌 / 敦煌莫高</strong>（均仅 <code>吉隆坡</code> 1 点）、<strong>德宏芒市</strong>（仅 <code>曼德勒</code> 1 点）、<strong>喀什徕宁</strong>（仅 <code>伊斯兰堡</code> 1 点）、<strong>伊犁伊宁</strong>（2024.06 刚改名，仅 <code>阿拉木图</code> 1 点）；另有 8 座仅通 2 点（长春、银川、威海、扬州泰州、运城、海拉尔、佳木斯、西双版纳）。
        </li>
        <li>
          <strong>第四阵营（<code>1D</code> “零外国客班 · 仅港澳台或纯国际货运型”挂牌国际机场）：共 <code>5 座</code>（占 6.3%）。</strong>
          这里有两座是<strong>国家战略分工主动为之</strong>：<strong>成都双流国际机场（<code>CTU</code>）</strong>因“两场一体”将国际客班 100% 移交天府，仅保留港澳台地区客班与国际全货机；<strong>鄂州花湖国际机场（<code>EHU</code>，2024.05 获批更名）</strong>作为顺丰主基地与亚洲首个专业货运枢纽，通达法兰克福、列日、芝加哥、布达佩斯等 22+ 个国际全货机航点，本就不以国际客运为主。但另外三座则是<strong>苏北苏中口岸客运退潮的缩影</strong>：<strong>徐州观音国际机场（<code>XUZ</code>）、南通兴东国际机场（<code>NTG</code>）</strong>在 2026 定期客班表上外国航点全部归零，仅靠<strong>香港线（港澳台地区航线）</strong>撑住出入境大厅；<strong>淮安涟水国际机场（<code>HIA</code>）</strong>境外定期客班为零，仅余国际全货机运行。
        </li>
        <li>
          <strong>第五阵营（<code>1E</code> “有名无实 · 2026 零境外定期客货航班”空壳挂牌国际机场）：共 <code>6 座</code>（占 7.6%）。</strong>
          它们在航站楼屋顶堂堂正正挂着民航局批复的“国际机场”四个大字，配有全套海关、边检国际联检厅，但在 2026 常态定期航班表上<strong>外国客运 = 0、港澳台客运 = 0、国际全货机 = 0</strong>（偶有极零星旅游包机亦无法形成航季正班）：<strong>青海西宁曹家堡国际机场（<code>XNN</code>，全国唯一零常态境外正班的省会国际机场！）、内蒙古包头东河国际机场（<code>BAV</code>）、内蒙古二连浩特赛乌素国际机场（<code>ERL</code>）、江苏连云港花果山国际机场（<code>LYG</code>）、广东湛江吴川国际机场（<code>ZHA</code>）</strong>，以及极具戏剧性的<strong>浙江舟山普陀山国际机场（<code>HSN</code>——2024 年 3 月才刚刚获民航局批复更名为“国际机场”，但直至 2026 年仍未开出常态国际定期正班！）</strong>。
        </li>
        <li>
          <strong>第六阵营（<code>2A</code> 反向奇观——“无名有实”，只叫“××机场”却真正在飞国际/港澳台/外货航线）：共 <code>7 座</code>！</strong>
          <ul>
            <li><strong>无“国际”之名、却飞着外国客机的 3 座黑马：</strong><strong>云南大理凤仪机场（<code>DLU</code>）</strong>凭国家口岸办批复的“临时航空口岸开放”，在 2025–2026 一口气飞起了<strong>吉隆坡、新加坡、曼谷/河内 + 香港</strong>——<strong>一座名字不带“国际”的支线机场，外国航点数竟然超过了全国 32 座正式挂牌的“国际机场”！</strong>此外还有<strong>秦皇岛北戴河机场（<code>BPE</code>，飞海参崴/哈巴罗夫斯克/布拉戈维申斯克 3 条对俄季节线）</strong>与<strong>福建武夷山机场（<code>WUS</code>，航空口岸飞首尔旅游线）</strong>。</li>
            <li><strong>无“国际”之名、却飞着香港客班或国际全货机的 4 座口岸：</strong><strong>浙江义乌机场（<code>YIW</code>，早在 2014 年即获批开放航空口岸，常态执飞香港客班与国际货运，但因军民合用机场属性长期未走更名程序，至今仍叫“义乌机场”！）</strong>、<strong>湖北襄阳刘集机场（<code>XFN</code>，2023 口岸开放飞香港线，尚未更名）</strong>、<strong>湖南岳阳三荷机场（<code>YYA</code>，2026 年 9 月航空口岸常态化运营天津货航飞曼谷、达卡、河内全货机）</strong>、<strong>浙江嘉兴南湖机场（<code>JNH</code>，长三角专业货运口岸）</strong>。</li>
          </ul>
        </li>
        <li>
          <strong>第七阵营（<code>2B</code> 纯国内机场及 5 座“休眠口岸”）：共 <code>190 座</code>。</strong>其中有 5 座（<strong>洛阳北郊、北海福成、梅州梅县、齐齐哈尔三家子、万州五桥</strong>）其实早已获批国家一类航空口岸（具备升级国际机场的资格），只是既没改名“国际机场”，2026 年境外航线也处于休眠归零状态。
        </li>
      </ul>

      <h3 id="sec-ch10-why">二、 深度制度追问：为什么会出现“79 座挂牌却有 32 座空心化/独苗化”与“江苏 9/9 全员国际机场”？</h3>
      <p>这种“名实倒挂”绝非偶然，而是中国<strong>航空口岸审批制度、行政命名棘轮效应、地方政绩锦标赛与 2024 禁补令急刹车</strong>四股力量在时间轴上剧烈错位碰撞的产物：</p>
      <ol>
        <li>
          <strong>制度根源一：“硬件验收拿牌”与“市场航线存续”彻底脱钩，且命名具有“能上不能下”的单向棘轮效应！</strong>
          根据国务院口岸办审理规程与中国民航局《民用机场名称管理办法》（2023 年 10 月修订，2024 年 1 月施行），一座机场要想改名“××国际机场”，核心前提只有两条：<strong>① 列入国家口岸发展规划并获国务院批复作为对外开放一类航空口岸；② 建好国际航站楼/国际区，通过海关、边检、海事等联检单位的物理硬件与信息化验收</strong>。注意——<strong>审批看的是“你有没有建好海关边检通道的硬件资质”，而不是“你能不能靠市场赚到国际客流”！</strong>更关键的是，《办法》没有任何“连续 N 年无国际定期航班即摘牌降级回普通机场”的退出条款。一旦挂上“国际机场”牌匾，哪怕后来补贴断流、航线停光（如包头、连云港、西宁、湛江），牌匾也永远留在航站楼顶上！
        </li>
        <li>
          <strong>制度根源二：2023–2025 年“十四五口岸基建惯性集中交卷”恰好撞上“3+7+N 禁补令急刹车”！</strong>
          仔细看我们的普查表会发现一个极反常的细节：2023 年底至 2025 年初，民航局密集批复了<strong>临沂（23.12）、大同（24.01）、舟山（24.03）、运城（24.04）、博鳌（24.04）、鄂州（24.05）、伊宁（24.06）、恩施（25.03）</strong>等近 10 座三四线机场升级更名为“国际机场”！为什么国际航班最冷清的时候反而改名最多？因为一座一类航空口岸从“十三五/十四五”立项、征地扩建国际指廊、采购海关 CT 机到国务院验收，周期长达 <strong>5–7 年</strong>。它们都是在 2018–2019 年大干快上周期立项动工的，恰好在 2023–2025 年集中竣工验收拿牌！然而牌子刚挂上去，地方财政紧缩与 2024 年国家严禁地方违规补贴国际航线的铁令同时落地——<strong>“硬件刚毕业，补贴就断奶”</strong>，直接造就了舟山刚改名就零正班、临沂/博鳌/伊宁刚改名就只剩 1 条独苗的时代错位。
        </li>
        <li>
          <strong>制度根源三：为什么整整 20 座二三线国际机场不约而同只飞“1–2 条东南亚/日韩窄体线”？——“保牌经济学”的精算最优解！</strong>
          如果你去问一位三线城市口岸办主任，为什么全市每年宁可凑一点文旅包机团款，也要咬牙维持每周 2–3 班飞<strong>曼谷廊曼、吉隆坡或首尔仁川</strong>的 B737/A320 航班？答案叫<strong>“保口岸编制”</strong>：一类航空口岸正式开放后，海关、移民管理（边检）派驻了整建制科室与关员；如果全年连一班国际航班都没有，不仅联检大厅设备上亿投资彻底沦为审计问责的“闲置浪费典型”，下一轮国家口岸考核还面临缩编甚至休眠风险。而找低成本航司（亚航 AK、泰狮航 SL、越捷 VJ、春秋 9C）开一条每周 3 班的吉隆坡或曼谷窄体线，<strong>航程短、免签无门槛、旅行社容易切位兜底，全年花小钱就能交出“年出入境旅客 3–5 万人次、口岸常态化运行”的合格答卷</strong>——这就是全国 26.6% 的国际机场卡在“1–2 个外国航点”纹丝不动的制度密码！
        </li>
        <li>
          <strong>制度根源四：省际政绩锦标赛的极致标本——为什么“江苏十三太保”9 座机场 100% 全是“国际机场”，而浙江义乌、云南大理却不改名？</strong>
          看图 11-B 的省际对比堪称中国区域经济学的活教材：<strong>江苏省全省共 9 座民用运输机场（南京、苏南硕放、常州、南通、扬州泰州、盐城、徐州、淮安、连云港），竟然 9 座 100% 全员挂牌“国际机场”，创下全国唯一“省内无普通机场”的纪录！</strong>因为在苏南苏北地级市高度均衡且互不服输的“十三太保锦标赛”中，“拥有一类航空口岸 + 国际机场头衔”是开发区招商引资（尤其是台资、韩资、日资电子厂）的标配名片（比如盐城专为韩资起亚供应链死保首尔 1 条线，淮安专为台资富士康/臻鼎保货运）。但放到长三角高铁成网的残酷市场里，连云港、淮安、南通、徐州 4 座机场在 2026 年外国定期客班全部归零，常州、盐城、扬泰 3 座仅剩 1–2 点，全省 9 座国际机场里真正成网的只有南京与硕放 2 座！同样，<strong>内蒙古（6 座挂牌国际机场）</strong>因漫长俄蒙边境线获批大量口岸机场，但人口腹地不足导致包头、二连浩特彻底空置。反观<strong>大理凤仪机场</strong>与<strong>义乌机场</strong>，前者用足国务院“临时口岸开放”政策（每年批复延期即可执飞吉隆坡/新加坡/曼谷，省去正式一类口岸庞大的常驻编制负担），后者受制于军民合用产权协调懒得折腾更名，专注于把小商品卖向全球——<strong>里子永远比面子更重要</strong>。
        </li>
      </ol>
      <h3>三、 加入硬件维度：全国 276 座机场飞行区等级（4F / 4E / 4D / 4C）与国际航线错配分析</h3>
      <p>
        机场的<strong>飞行区等级（ICAO 标准）</strong>直接决定了跑道长度、宽度和滑行道间距能接什么飞机：<code>4C</code> 物理上只能停 B737/A320/C919 等窄体机；<code>4D</code> 放不下现代主流宽体机（B787/A350/A330 翼展达 60–65 米）；只有 <strong><code>4E</code> 和 <code>4F</code></strong> 才具备常态起降现代远程洲际宽体客机的硬件条件。把全国 276 座现役机场按飞行区等级拆开后，三个关键事实浮出水面：
      </p>
      <div class="table-wrap">
        <table class="report-table">
          <thead>
            <tr>
              <th>等级</th>
              <th>物理可起降最大机型</th>
              <th>全国数量(占比)</th>
              <th>挂牌国际</th>
              <th>实飞外客</th>
              <th>真枢纽(1A)</th>
              <th>独苗(1C)</th>
              <th>零外客(1D/1E)</th>
              <th>挂牌场均外客点</th>
            </tr>
          </thead>
          <tbody>
            {airfield_rows_html}
          </tbody>
        </table>
      </div>
      <ul>
        <li><strong>硬件层面的窄体机“物理宿命”：</strong>全国 276 座机场中，<code>4C</code>（185 座，67.0%）+ <code>3C</code>（2 座）+ 放不下主流宽体的 <code>4D</code>（36 座，13.0%）合计高达 <strong>223 座（占全国 80.8%！）</strong>——全国真正能起降 B777/B787/A350/A330 的 <code>4F + 4E</code> 机场总共只有 <strong>53 座（19.2%）</strong>。这从混凝土跑道层面解释了为什么二三线永远被 B737 和 A320 统治。</li>
        <li><strong>4F 绝对统治国际网，但部分 4E 出现“硬件超前、航线空置”：</strong>19 座 <code>4F</code> 机场全部挂牌国际，其中 17 座是真国际枢纽，挂牌场均飞 <strong>32.8 个外国城市</strong>（仅双流主动移交天府、呼和浩特盛乐刚转场尚在培育）。而 34 座 <code>4E</code> 机场场均外客点骤降至 <strong>5.8 城</strong>，其中<strong>西宁曹家堡（4E）、湛江吴川（4E）、南通兴东（4E）</strong>耗资巨大建成宽体级硬件，2026 外国定期客班却归零；<strong>南昌（4E，仅 1 城）、长春（4E，仅 2 城）、银川（4E，仅 2 城）</strong>也长期“花 4E 的钱、飞 4C 的班”。</li>
        <li><strong>13 座 4C 窄体机场挂牌“国际机场”：</strong>包括大同、海拉尔、满洲里、二连浩特、延吉、佳木斯、牡丹江、盐城、舟山、恩施、博鳌、芒市、伊宁——它们受限于 4C 硬件，天生只能执飞 2–4 小时周边日韩/东南亚/俄蒙窄体线；而 <code>4D</code> 梯队里只有<strong>张家界荷花（4D）</strong>一座靠韩国免签游用纯窄体机冲进了 10 城俱乐部。</li>
      </ul>
    </section>

    <!-- =================================================================== -->
    <!-- CHAPTER 11 -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-ch11">
      <span class="chapter-num">CHAPTER 11 · 全球 4,038 座机场同源横评与中欧俄领空实证</span>
      <h2>第十一篇 跳出中国看世界：全球 4,038 座机场同源库下的“中欧美日韩结构横评”与中欧 90.1% 领空垄断</h2>

      <p>
        只盯着中国内部看，容易陷入两个误区：一是觉得“欧洲随便一个国家满地都是国际机场，中国二三线国际化太弱”；二是对中欧航线的地缘重塑缺乏全球同源实证。我们直接下载并挖掘了全球每周更新的公开航线数据库 <code>Jonty/airline-route-data</code>（<strong>21.89 MB，覆盖全球 4,038 座机场</strong>，自带精确承运航司、直线里程 <code>km</code> 与实际排班飞行时长 <code>min</code>），用同一把尺子把中国放进全球版图里横评。
      </p>

      <div class="callout">
        <div class="callout-title">全球 4,038 座机场同源实证的三大震撼结论</div>
        <ul style="margin-bottom:0">
          <li><strong>① 交叉验证中国普查精度（误差 &lt;1.4%）：</strong>独立全球库测得中国内地有国际/境外客运航线的机场为 <strong>72 座（27.2%）</strong>，与我们前文 276 座双语普查算出的 <strong>71 座</strong>高度吻合。</li>
          <li><strong>② 破除“欧洲满地国际机场”的统计幻觉：</strong>法兰克福（275 国际点，均飞 <strong>5.1h</strong>）、阿姆斯特丹（269 国际点，均飞 <strong>4.8h</strong>）之所以国际占比高达 96%–100%，是因为欧洲小国林立，飞 1.5 小时跨申根国界全算国际线；而<strong>上海浦东（102 国际点，均飞 8.2h）与纽约 JFK（120 国际点，均飞 8.1h）、亚特兰大 ATL（88 国际点）</strong>才是同物种的大陆型巨无霸！美国 632 座机场仅 <strong>12.7%</strong> 有国际线，日本场均国际点（<strong>9.2</strong>）甚至低于中国（<strong>12.9</strong>）。</li>
          <li><strong>③ 中欧直飞走廊中方承运垄断高达 <code>{cn_eu_corr['cn_carrier_share_pct']}%</code>：</strong>中国内地 ↔ 欧洲 32 国（不含俄白）共 <strong>{cn_eu_corr['total_city_pairs']} 条直飞航线</strong>，其中<strong>中方独家直飞 {cn_eu_corr['cn_only_pairs']} 条（88.7%）</strong>、中欧共飞仅 {cn_eu_corr['both_fly_pairs']} 条、欧方独家仅 {cn_eu_corr['eu_only_pairs']} 条！俄罗斯领空互禁迫使欧方南绕土耳其—高加索—中亚多耗 2–4 小时，彻底重塑了欧亚天空格局。</li>
        </ul>
      </div>

      <figure class="figure-card">
        <img src="{figs['eu_detour']}" alt="中欧俄领空绕飞墙与全球24大枢纽横评可视化"/>
        <figcaption class="fig-caption">
          <strong>图 12（中欧 115 条直飞走廊与俄领空绕飞墙实景渲染）：</strong>蓝弧代表中方航司 102 条向北直穿西伯利亚领空的独家直飞航线；猩红折线展示欧洲航司被迫经土耳其—高加索—里海—中亚南线大绕飞（单程增耗 2–4 小时与巨额航油）。可直接在项目 2D/3D 交互工作室中实时缩放拖拽。
        </figcaption>
      </figure>

      <h3>一、 全球 24 大超级枢纽国际通达度同源横评表</h3>
      <div class="table-wrap">
        <table class="report-table">
          <thead>
            <tr>
              <th>枢纽机场</th>
              <th>区域</th>
              <th>总航点</th>
              <th>国内点</th>
              <th>国际/境外点</th>
              <th>国际占比</th>
              <th>通达国</th>
              <th>国际航司</th>
              <th>国际均飞时长</th>
            </tr>
          </thead>
          <tbody>
            {global_hub_rows_html}
          </tbody>
        </table>
      </div>

      <h3>二、 中欧美日韩 10 国机场国际化结构对比表</h3>
      <div class="table-wrap">
        <table class="report-table">
          <thead>
            <tr>
              <th>国家/地区</th>
              <th>库内通航机场</th>
              <th>有国际线机场</th>
              <th>国际机场占比</th>
              <th>场均国际航点</th>
              <th>Top 3 集中度</th>
              <th>Top 3 国际枢纽（国际航点数）</th>
            </tr>
          </thead>
          <tbody>
            {global_ctry_rows_html}
          </tbody>
        </table>
      </div>

      <figure class="figure-card">
        <img src="{figs['globe3d']}" alt="中国民航 3D WebGL 旋转地球航线工作室实机渲染"/>
        <figcaption class="fig-caption">
          <strong>图 13（3D WebGL 旋转地球航线工作室实景）：</strong>彻底消除平面地图跨太平洋日界线变形，在 3D 球面上呈现真实跨北太平洋/极地大圆航路与 84 国 3D 版图抬升点亮效果（详见项目 <code>web/globe_3d_studio.html</code>）。
        </figcaption>
      </figure>
    </section>

    <!-- =================================================================== -->
    <!-- APPENDIX TABLES -->
    <!-- =================================================================== -->
    <section class="chapter" id="sec-app">
      <span class="chapter-num">APPENDIX · 核心实证数据总表</span>
      <h2>附录一：36 组（50+个）真实标志性航班号与执飞机型 2019 vs 2026 对照总表</h2>
      <div class="table-wrap">
        <table class="report-table">
          <thead>
            <tr>
              <th>航班号</th>
              <th>承运航司</th>
              <th>航线</th>
              <th>2019 执飞机型与排班</th>
              <th>2026 执飞机型与现状</th>
              <th>周频(19→26)</th>
              <th>演进模式</th>
              <th>底层机制解析</th>
            </tr>
          </thead>
          <tbody>
            {flights_rows_html}
          </tbody>
        </table>
      </div>

      <h2 style="margin-top:32px">附录二：28 座一二三线机场 2019-12 vs 2026-12 全量“外航与国际/港澳台航点”实测 Diff 总表</h2>
      <p class="muted" style="margin-bottom:8px">说明：提取自 10,142 条客运历史版本比对库（<code>master_26_airports_2019_vs_2026_routes.csv</code>），清晰展示每座机场外航进退、国际/地区航点留存、消亡与新生明细。</p>
      <div class="table-wrap">
        <table class="report-table">
          <thead>
            <tr>
              <th>机场</th>
              <th>梯队</th>
              <th>外航数(19→26)</th>
              <th>国际/地区航点(19→26)</th>
              <th>航点存/亡/新</th>
              <th>港澳台点(19→26)</th>
              <th>2026代表性已消失航点</th>
              <th>2026代表性新增航点</th>
            </tr>
          </thead>
          <tbody>
            {wiki_rows_html}
          </tbody>
        </table>
      </div>

      <h2 style="margin-top:32px">附录三：全国 86 座（79 座挂牌“国际机场” + 7 座“无名有实”口岸机场）2026 实际航线 1:1 对齐普查总表</h2>
      <p class="muted" style="margin-bottom:8px">说明：覆盖中国内地全部 276 座现役颁证运输机场中所有法定/商业挂牌带“国际”的 79 座机场及名不带“国际”但实飞境外客货航线的 7 座机场（其余 190 座均为无境外航班的纯国内支线机场，可查阅 <code>data/intl_census/china_all_276_airports_intl_census_clean.csv</code>）。</p>
      <div class="table-wrap">
        <table class="report-table">
          <thead>
            <tr>
              <th style="width:34px">#</th>
              <th style="width:52px">省区</th>
              <th style="width:170px">机场法定/挂牌名称</th>
              <th style="width:50px">名带国际</th>
              <th style="width:155px">2026 实测对齐分类</th>
              <th style="width:56px">外国客点</th>
              <th style="width:56px">港澳台点</th>
              <th style="width:50px">国际货机</th>
              <th>2026 实飞境外航点样本与更名/口岸批注</th>
            </tr>
          </thead>
          <tbody>
            {intl_86_rows_html}
          </tbody>
        </table>
      </div>
    </section>

    <footer style="margin-top:40px;padding-top:18px;border-top:1px solid var(--border);font-size:0.79rem;color:var(--ink-muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px">
      <span>2019 vs 2026 中国内地民航全维度深度研究总报告（HTML / PDF 统一旗舰版）</span>
      <span>数据基准：CAAC 统计公报与航季计划 · 交通部 2026 月报 · OpenFlights (8,160) · Wiki Revision Diff (10,142) · OurAirports · OAG/BTS</span>
    </footer>

  </main>
</div>

</body>
</html>
"""

    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    size_mb = os.path.getsize(OUT_HTML) / (1024 * 1024)
    print(f"Generated standalone unified HTML monograph -> {OUT_HTML} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    build_html()
