# -*- coding: utf-8 -*-
r"""
生成第 11 张高分辨率出版级专题计量大图 fig11_intl_airports_name_vs_reality.png (200 DPI)，
并将《第十篇：全国 276 座机场“国际机场”挂牌名义 vs 2026 实际国际航线 1:1 对齐普查与制度根源》
无缝注入统一旗舰 HTML 与 PDF 总报告中。
"""

import csv
import json
import os
import shutil
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CENSUS_DIR = os.path.join(BASE_DIR, "data", "intl_census")
FIG_DIR = os.path.join(BASE_DIR, "report", "figures")
ARTIFACT_DIR = None


def make_fig11():
    all_rows = list(csv.DictReader(open(os.path.join(CENSUS_DIR, "china_all_276_airports_intl_census_clean.csv"), "r", encoding="utf-8-sig")))
    focus = json.load(open(os.path.join(CENSUS_DIR, "china_named_vs_actual_intl_alignment_2026.json"), "r", encoding="utf-8"))

    fig = plt.figure(figsize=(16.5, 11.2), dpi=200, facecolor="#F8FAFC")
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.05], width_ratios=[1.08, 1.0], hspace=0.34, wspace=0.24)

    fig.suptitle(
        "图 11  中国内地 276 座现役运输机场“国际机场”法定挂牌 vs 2026 实际国际航线全量对齐普查",
        fontsize=16, fontweight="bold", color="#0F172A", y=0.97
    )
    fig.text(
        0.5, 0.935,
        "数据口径：全国 276 座现役颁证运输机场（不含港澳台）1:1 对齐民航局《民用机场名称管理办法》批复名录与 2026 冬春航季中英双语定期航点表",
        ha="center", fontsize=10, color="#475569"
    )

    # ---------------- Panel A: 79 Named International Airports + 7 Unnamed Ports Breakdown ----------------
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor("#FFFFFF")
    labels_a = [
        "1A 真国际枢纽/干线\n(名带国际 · 外国客运≥10城)",
        "1B 区域常态国际机场\n(名带国际 · 外国客运3-9城)",
        "1C 微弱独苗保牌型\n(名带国际 · 仅1-2个外国点!)",
        "1D 无外国客班·偏科型\n(仅港澳台客运或纯全货机)",
        "1E 有名无实·空壳挂牌型\n(2026零境外定期客货航班!)",
        "2A 反向奇观·无名有实型\n(名不带国际 · 实飞境外客/货!)",
    ]
    counts_a = [25, 22, 21, 5, 6, 7]
    colors_a = ["#1D4ED8", "#0284C7", "#F59E0B", "#8B5CF6", "#DC2626", "#10B981"]
    examples_a = [
        "浦东97/白云87/首都77/大兴50/深圳46…贵阳10",
        "济南8/硕放7/温州7(含欧洲)/泉州4/潮汕4/合肥3…",
        "虹桥2(精品)/南昌1(仅曼谷)/盐城1/临沂1/博鳌1…",
        "双流(仅港澳台+货)/鄂州花湖(纯货)/徐州/南通/淮安",
        "包头/二连浩特/连云港/舟山(24新批)/湛江/西宁",
        "大理(3外+港)/北戴河(俄3)/武夷山/义乌/襄阳/岳阳/嘉兴",
    ]

    y_pos = np.arange(len(labels_a))[::-1]
    bars = ax1.barh(y_pos, counts_a, color=colors_a, height=0.62, edgecolor="none", alpha=0.92)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(labels_a, fontsize=9.2, fontweight="bold", color="#1E293B")
    ax1.set_xlim(0, 44)
    ax1.set_xlabel("机场数量（座）", fontsize=9.5, color="#334155")
    ax1.set_title("A. 79 座挂牌“国际机场”成色拆解与 7 座“无名有实”口岸对比", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    for sp in ["top", "right"]:
        ax1.spines[sp].set_visible(False)

    for bar, cnt, ex in zip(bars, counts_a, examples_a):
        pct = f" (占79座之 {cnt/79*100:.1f}%)" if cnt != 7 else " (占197座非国际名之 3.6%)"
        ax1.text(
            bar.get_width() + 0.6, bar.get_y() + bar.get_height() / 2 + 0.11,
            f"{cnt} 座{pct}", va="center", fontsize=9.2, fontweight="bold", color="#0F172A"
        )
        ax1.text(
            bar.get_width() + 0.6, bar.get_y() + bar.get_height() / 2 - 0.16,
            ex, va="center", fontsize=7.7, color="#475569"
        )

    # ---------------- Panel B: Provincial "International Plaque Inflation" ----------------
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor("#FFFFFF")

    prov_stats = defaultdict(lambda: {"total": 0, "strong": 0, "weak_1_2": 0, "zero_foreign": 0, "named": 0})
    for r in all_rows:
        p = r["province"].replace("维吾尔自治区", "").replace("壮族自治区", "").replace("回族自治区", "").replace("自治区", "").replace("省", "").replace("市", "")
        prov_stats[p]["total"] += 1
        if r["named_international"] == "是":
            prov_stats[p]["named"] += 1
            f_cnt = int(r["foreign_pax_dests_2026"])
            if f_cnt >= 3:
                prov_stats[p]["strong"] += 1
            elif f_cnt >= 1:
                prov_stats[p]["weak_1_2"] += 1
            else:
                prov_stats[p]["zero_foreign"] += 1

    top_provs = sorted(prov_stats.items(), key=lambda kv: (kv[1]["named"], kv[1]["zero_foreign"]), reverse=True)[:12]
    p_names = [f"{p} (共{d['total']}座)" for p, d in top_provs][::-1]
    v_strong = np.array([d["strong"] for _, d in top_provs][::-1])
    v_weak = np.array([d["weak_1_2"] for _, d in top_provs][::-1])
    v_zero = np.array([d["zero_foreign"] for _, d in top_provs][::-1])

    yp2 = np.arange(len(p_names))
    ax2.barh(yp2, v_strong, color="#1D4ED8", height=0.6, label="常态国际线 (外国≥3城)")
    ax2.barh(yp2, v_weak, left=v_strong, color="#F59E0B", height=0.6, label="独苗保牌 (仅1-2城)")
    ax2.barh(yp2, v_zero, left=v_strong + v_weak, color="#DC2626", height=0.6, label="0外国定期客班 (空壳/纯货/仅港)")

    ax2.set_yticks(yp2)
    ax2.set_yticklabels(p_names, fontsize=9.2, fontweight="bold", color="#1E293B")
    ax2.set_xlim(0, 12.2)
    ax2.set_xlabel("挂牌“国际机场”数量（座）", fontsize=9.5, color="#334155")
    ax2.set_title("B. 各省“国际机场牌匾通胀榜”Top 12（江苏 9/9 全员国际机场奇观）", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
    ax2.legend(loc="lower right", fontsize=8.3, framealpha=0.92)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    for sp in ["top", "right"]:
        ax2.spines[sp].set_visible(False)

    for idx, (p, d) in enumerate(top_provs[::-1]):
        tot_n = d["named"]
        ratio_txt = f"{tot_n}座 (占全省{tot_n/d['total']*100:.0f}%)"
        ax2.text(tot_n + 0.18, idx, ratio_txt, va="center", fontsize=8.5, fontweight="bold", color="#0F172A")

    # ---------------- Panel C: Long-Tail Cliff of All 79 Named International Airports ----------------
    ax3 = fig.add_subplot(gs[1, :])
    ax3.set_facecolor("#FFFFFF")

    named_79 = [r for r in focus if r["named_international"] == "是"]
    named_79.sort(key=lambda x: (-int(x["foreign_pax_dests_2026"]), -int(x["hkmotw_pax_dests_2026"]), x["iata"]))

    xs = np.arange(len(named_79))
    ys_f = [int(r["foreign_pax_dests_2026"]) for r in named_79]
    ys_r = [int(r["hkmotw_pax_dests_2026"]) for r in named_79]

    bar_colors = [
        "#1D4ED8" if f >= 10 else ("#0284C7" if f >= 3 else ("#F59E0B" if f >= 1 else "#DC2626"))
        for f in ys_f
    ]
    ax3.bar(xs, ys_f, color=bar_colors, width=0.76, label="外国定期客运航点数")
    ax3.bar(xs, ys_r, bottom=ys_f, color="#38BDF8", width=0.76, alpha=0.65, label="港澳台地区客运航点数")

    ax3.axhline(10, color="#1D4ED8", linestyle="--", linewidth=1.1, alpha=0.7)
    ax3.text(77.5, 11.5, "真国际枢纽/干线门槛 (10城)：仅 25 座达标", ha="right", fontsize=8.8, color="#1D4ED8", fontweight="bold")
    ax3.axhline(3, color="#D97706", linestyle=":", linewidth=1.1, alpha=0.8)

    # Shaded tail box for the 32 airports with <=2 foreign routes
    ax3.axvspan(46.5, 78.6, color="#FEF2F2", alpha=0.75, zorder=0)
    ax3.text(
        62.5, 62,
        "尾部断崖区：多达 32 座挂牌“国际机场”（占 40.5%）\n外国客运航点 ≤ 2 个！\n• 21 座仅 1–2 个外国点（12 座全世界仅飞 1 城，如南昌/盐城/临沂/博鳌）\n• 5 座外国客班=0（双流迁天府、鄂州纯货运、徐州/南通仅香港、淮安仅货机）\n• 6 座境外客货彻底=0（包头/二连浩特/连云港/舟山/湛江/西宁）",
        ha="center", va="center", fontsize=9.0, color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.55", facecolor="#FFF1F2", edgecolor="#FCA5A5", lw=1.2)
    )

    short_labels = [r["iata"] for r in named_79]
    ax3.set_xticks(xs)
    ax3.set_xticklabels(short_labels, rotation=90, fontsize=7.1, fontweight="bold", color="#334155")
    ax3.set_xlim(-0.8, 78.8)
    ax3.set_ylim(0, 108)
    ax3.set_ylabel("2026 境外定期客运航点数（个）", fontsize=9.5, color="#334155")
    ax3.set_title("C. 全国 79 座挂牌“国际机场”境外客运航点数长尾断崖曲线（头部 5 强吞噬洲际网络 vs 尾部 32 座空心化）", fontsize=11.5, fontweight="bold", color="#0F172A", pad=10)
    ax3.legend(loc="upper right", fontsize=8.8)
    ax3.grid(axis="y", linestyle="--", alpha=0.35)
    for sp in ["top", "right"]:
        ax3.spines[sp].set_visible(False)

    # Annotate key landmarks with staggered offsets so top-5 bars never collide
    landmarks = [
        (0, "浦东 97+4", 0.0, 3.2),
        (1, "白云 87+3", 2.3, 5.0),
        (2, "首都 77+3", 3.4, 4.5),
        (3, "大兴 50+2", 4.0, 11.0),
        (4, "深圳 46+3", 5.2, 4.0),
        (11, "厦门 23+4", 0.0, 6.0),
        (24, "贵阳 10+2", 0.0, 6.5),
        (57, "南昌 1", 0.0, 6.5),
        (68, "双流 0+1", 0.0, 6.5),
        (75, "舟山 0", 0.0, 6.5),
    ]
    for idx_mark, label_cn, dx, dy in landmarks:
        if idx_mark < len(named_79):
            tot_v = ys_f[idx_mark] + ys_r[idx_mark]
            ax3.annotate(
                label_cn,
                xy=(idx_mark, tot_v),
                xytext=(idx_mark + dx, tot_v + dy),
                ha="center", fontsize=7.6, fontweight="bold", color="#0F172A",
                arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.7)
            )

    out_path = os.path.join(FIG_DIR, "fig11_intl_airports_name_vs_reality.png")
    fig.savefig(out_path, dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved {out_path}.")


if __name__ == "__main__":
    make_fig11()
