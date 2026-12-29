(function () {
  "use strict";

  const DATA = window.AVIATION_2019_2026;
  if (!DATA) {
    console.error("AVIATION_2019_2026 data bundle not found!");
    return;
  }

  echarts.registerMap("china", window.CHINA_GEOJSON);
  echarts.registerMap("world", window.WORLD_GEOJSON);

  const CATEGORY_META = {
    ALL: { label: "全部代表航线", color: "#38bdf8" },
    "新兴国际暴涨线": { label: "新兴国际暴涨(中亚/中东/免签)", color: "#10b981" },
    "西进北上文旅干支爆发线": { label: "西进北上长航距爆发(>2000km)", color: "#06b6d4" },
    "双机场迁移与超级快线": { label: "双机场迁移与核心快线", color: "#60a5fa" },
    "欧洲领空博弈重构线": { label: "欧洲领空博弈(内进外退)", color: "#a78bfa" },
    "北美与日本收缩线": { label: "北美冰封与日本腰斩线", color: "#f59e0b" },
    "高铁挤压萎缩停航线": { label: "高铁挤压萎缩/停航(300-1200km)", color: "#fb7185" },
    "二线洲际断流线": { label: "二线洲际断流(禁补令退潮)", color: "#ef4444" },
  };

  const state = {
    mapScope: "world",
    yearMode: "diff",
    category: "ALL",
    selectedAirport: "ALL",
    activeDiveIndex: 0,
    hubChartMode: "pax", // 'pax' | 'intercont' | 'distance'
    tableTab: "linked4d", // 'linked4d' | 'flights' | 'fleet' | 'routes' | 'hubs'
    searchQuery: "",
    playTimer: null,
  };

  const hubByIata = {};
  DATA.hubs.forEach((h) => {
    hubByIata[h.iata] = h;
  });

  // Map concrete flights by airport code for rich tooltips & inspector
  const flightsByAirport = {};
  (DATA.flights || []).forEach((fl) => {
    const tokens = fl.route_iata.split(/[-/]/);
    tokens.forEach((tk) => {
      const code = tk.trim();
      if (code.length === 3) {
        flightsByAirport[code] = flightsByAirport[code] || [];
        if (!flightsByAirport[code].includes(fl)) {
          flightsByAirport[code].push(fl);
        }
      }
    });
  });

  // Chart instances
  const mapChart = echarts.init(document.getElementById("routeMapChart"));
  const chartFleet = echarts.init(document.getElementById("chartFleet"));
  const chartScissors = echarts.init(document.getElementById("chartScissors"));
  const chartCorridors = echarts.init(document.getElementById("chartCorridors"));
  const chartHubs = echarts.init(document.getElementById("chartHubs"));

  function findMatchingFlightBenchmark(orig, dest) {
    if (!DATA.flights) return null;
    return DATA.flights.find(
      (fl) =>
        (fl.route_iata.includes(orig) && fl.route_iata.includes(dest)) ||
        (fl.hub_focus === orig && fl.route_iata.includes(dest))
    );
  }

  function getFilteredRoutes() {
    return DATA.routes.filter((r) => {
      if (state.mapScope === "china" && r.scope !== "国内") return false;
      if (state.category !== "ALL" && r.category !== state.category) return false;
      if (
        state.selectedAirport !== "ALL" &&
        r.origin_iata !== state.selectedAirport &&
        r.dest_iata !== state.selectedAirport
      ) {
        return false;
      }
      return true;
    });
  }

  function routeVisualStyle(r) {
    if (state.yearMode === "2019") {
      const f = r.weekly_flights_2019;
      if (f <= 0) return { show: false };
      return {
        show: true,
        showEffect: true,
        color: r.scope === "国内" ? "#38bdf8" : "#a78bfa",
        width: Math.max(1.2, Math.min(5.5, Math.sqrt(f) * 0.34)),
        opacity: 0.68,
        type: "solid",
        period: Math.max(3.2, 8.5 - Math.min(5, Math.log10(f + 1) * 2.2)),
        symbolSize: Math.max(3.5, Math.min(8, Math.sqrt(f) * 0.48)),
      };
    }

    if (state.yearMode === "2026") {
      const f = r.weekly_flights_2026;
      if (f <= 0) {
        return {
          show: r.weekly_flights_2019 > 0,
          showEffect: false,
          color: "#ef4444",
          width: 1.3,
          opacity: 0.42,
          type: "dashed",
        };
      }
      const isNew = r.weekly_flights_2019 === 0;
      return {
        show: true,
        showEffect: true,
        color: isNew ? "#10b981" : r.scope === "国内" ? "#38bdf8" : "#c084fc",
        width: Math.max(1.2, Math.min(5.8, Math.sqrt(f) * 0.34)),
        opacity: 0.75,
        type: "solid",
        period: Math.max(3.0, 8.5 - Math.min(5.2, Math.log10(f + 1) * 2.2)),
        symbolSize: Math.max(3.5, Math.min(8.5, Math.sqrt(f) * 0.5)),
      };
    }

    const isTerminated = r.weekly_flights_2019 > 0 && r.weekly_flights_2026 === 0;
    const isNew = r.weekly_flights_2019 === 0 && r.weekly_flights_2026 > 0;
    let color = "#60a5fa";
    if (isTerminated) color = "#ef4444";
    else if (isNew || r.pct_change >= 35) color = "#10b981";
    else if (r.pct_change >= 0) color = "#38bdf8";
    else if (r.pct_change > -50) color = "#f59e0b";
    else color = "#fb7185";

    const mag = Math.max(r.weekly_flights_2019, r.weekly_flights_2026, 4);
    return {
      show: true,
      showEffect: !isTerminated && r.weekly_flights_2026 > 0,
      color,
      width: isTerminated ? 1.7 : Math.max(1.4, Math.min(5.5, Math.sqrt(mag) * 0.33)),
      opacity: isTerminated ? 0.65 : 0.78,
      type: isTerminated || r.pct_change <= -45 ? "dashed" : "solid",
      period: r.pct_change >= 30 ? 3.6 : 6.2,
      symbolSize: isNew || r.pct_change >= 35 ? 6.5 : 4.2,
    };
  }

  function renderMap(preserveZoom) {
    const routes = getFilteredRoutes();
    const activeLines = [];
    const effectLines = [];
    const airportNodesMap = {};

    routes.forEach((r) => {
      const st = routeVisualStyle(r);
      if (!st.show) return;

      const lineObj = {
        coords: [
          [r.origin_lon, r.origin_lat],
          [r.dest_lon, r.dest_lat],
        ],
        routeData: r,
        flightMatch: findMatchingFlightBenchmark(r.origin_iata, r.dest_iata),
        lineStyle: {
          color: st.color,
          width: st.width,
          opacity: st.opacity,
          type: st.type,
          curveness: r.scope === "国内" ? 0.22 : 0.26,
        },
      };
      activeLines.push(lineObj);

      if (st.showEffect) {
        effectLines.push({
          coords: lineObj.coords,
          routeData: r,
          lineStyle: {
            color: st.color,
            width: 0,
            opacity: 0,
            curveness: r.scope === "国内" ? 0.22 : 0.26,
          },
          effect: {
            show: true,
            period: st.period,
            trailLength: 0.28,
            color: st.color,
            symbol: "arrow",
            symbolSize: st.symbolSize,
          },
        });
      }

      [
        { iata: r.origin_iata, name: r.origin_name, lon: r.origin_lon, lat: r.origin_lat },
        { iata: r.dest_iata, name: r.dest_name, lon: r.dest_lon, lat: r.dest_lat },
      ].forEach((pt) => {
        if (!airportNodesMap[pt.iata]) {
          airportNodesMap[pt.iata] = {
            iata: pt.iata,
            name: pt.name,
            lon: pt.lon,
            lat: pt.lat,
            hub: hubByIata[pt.iata] || null,
          };
        }
      });
    });

    if (state.selectedAirport === "ALL" && state.category === "ALL") {
      DATA.hubs.forEach((h) => {
        if (!airportNodesMap[h.iata]) {
          airportNodesMap[h.iata] = {
            iata: h.iata,
            name: h.name_cn,
            lon: h.lon,
            lat: h.lat,
            hub: h,
          };
        }
      });
    }

    const scatterData = Object.values(airportNodesMap).map((node) => {
      const h = node.hub;
      let size = 7;
      let nodeColor = "#e2e8f0";
      if (h) {
        const pax = state.yearMode === "2019" ? h.pax_2019_wan : h.pax_2026e_wan;
        size = Math.max(7, Math.min(24, Math.sqrt(Math.max(pax, 30)) * 0.23));
        if (state.yearMode === "diff") {
          if (h.pax_chg_2026_vs_2019_pct >= 25) nodeColor = "#10b981";
          else if (h.pax_chg_2026_vs_2019_pct >= 5) nodeColor = "#38bdf8";
          else if (h.pax_chg_2026_vs_2019_pct >= 0) nodeColor = "#f59e0b";
          else nodeColor = "#f43f5e";
        } else {
          nodeColor = state.yearMode === "2019" ? "#60a5fa" : "#34d399";
        }
      } else {
        nodeColor = "#c084fc";
        size = 6.5;
      }

      if (node.iata === state.selectedAirport) {
        size += 5;
        nodeColor = "#facc15";
      }

      return {
        name: `${node.name} (${node.iata})`,
        iata: node.iata,
        value: [node.lon, node.lat, h ? h.pax_2026e_wan : 0],
        hub: h,
        symbolSize: size,
        itemStyle: {
          color: nodeColor,
          borderColor: "#081121",
          borderWidth: 1.5,
          shadowBlur: 10,
          shadowColor: nodeColor,
        },
        label: {
          show:
            node.iata === state.selectedAirport ||
            (h && h.pax_2026e_wan >= 4800) ||
            ["URC", "WUH", "HRB", "KHG", "LAX", "JFK", "LHR", "FRA", "ALA", "DXB", "ICN", "NRT", "SIN"].includes(
              node.iata
            ),
          formatter: () => node.name,
          position: "right",
          color: "#e2e8f0",
          fontSize: 11,
          backgroundColor: "rgba(7, 13, 25, 0.65)",
          padding: [2, 4],
          borderRadius: 3,
        },
      };
    });

    const isChina = state.mapScope === "china";
    const prevGeo = preserveZoom && mapChart.getOption() && mapChart.getOption().geo && mapChart.getOption().geo[0];

    mapChart.setOption(
      {
        tooltip: {
          trigger: "item",
          backgroundColor: "rgba(9, 17, 32, 0.96)",
          borderColor: "rgba(56, 189, 248, 0.45)",
          textStyle: { color: "#f1f5f9", fontSize: 12 },
          formatter: (params) => {
            if (params.seriesType === "lines" && params.data.routeData) {
              const r = params.data.routeData;
              const fl = params.data.flightMatch;
              const sign = r.weekly_delta > 0 ? "+" : "";
              const pctStr =
                r.weekly_flights_2019 === 0
                  ? "全新开航/转场"
                  : `${r.pct_change > 0 ? "+" : ""}${r.pct_change}%`;
              const flHtml = fl
                ? `<div style="margin-top:5px;padding-top:5px;border-top:1px dashed rgba(148,163,184,0.25);font-size:11.5px">
                     <div style="color:#6ee7b7"><b>代表航班号：${fl.flight_no}</b> (${fl.airline})</div>
                     <div>2019机型：${fl.aircraft_2019}</div>
                     <div>2026机型：<b>${fl.aircraft_2026}</b></div>
                   </div>`
                : "";
              return `
                <div style="min-width:265px;max-width:340px;white-space:normal;line-height:1.58">
                  <div style="font-weight:700;font-size:13px;color:#7dd3fc;margin-bottom:3px">
                    ${r.origin_name}(${r.origin_iata}) ⇄ ${r.dest_name}(${r.dest_iata})
                  </div>
                  <div>类别：<span style="color:#fcd34d">${r.category}</span> · 航距 <b>${r.distance_km} km</b></div>
                  <div>单向周频：2019年 <b>${r.weekly_flights_2019}班</b> → 2026年 <b>${r.weekly_flights_2026}班</b> (${sign}${r.weekly_delta}, <b>${pctStr}</b>)</div>
                  ${flHtml}
                  <div style="margin-top:5px;color:#cbd5e1;font-size:11.5px">${r.note}</div>
                </div>
              `;
            }
            if (params.seriesType === "scatter") {
              const h = params.data.hub;
              if (!h) {
                return `<b>${params.data.name}</b><br/>国际/地区样本通航机场（点击可筛选关联航线）`;
              }
              const sign = h.pax_chg_2026_vs_2019_pct > 0 ? "+" : "";
              const fls = (flightsByAirport[h.iata] || []).slice(0, 3);
              const flLine = fls.length
                ? `<div style="margin-top:4px;color:#fcd34d;font-size:11.3px">标志航班：${fls.map((x) => x.flight_no.split("/")[0].trim()).join(" / ")}</div>`
                : "";
              return `
                <div style="min-width:245px;line-height:1.58">
                  <div style="font-weight:700;font-size:13px;color:#34d399">${h.name_cn} (${h.iata}) · ${h.hub_tier_2026}</div>
                  <div>2019 → 2026E：<b>${h.pax_2019_wan}万 → ${h.pax_2026e_wan}万 (${sign}${h.pax_chg_2026_vs_2019_pct}%)</b></div>
                  <div>国际占比：${h.intl_share_2019_pct}% → <b>${h.intl_share_2026_pct}%</b> | 洲际航点：${h.intercontinental_dests_2019} → <b>${h.intercontinental_dests_2026}</b></div>
                  ${flLine}
                  <div style="margin-top:4px;color:#94a3b8;font-size:11px">点击节点锁定航线并同步下方深度解剖舱</div>
                </div>
              `;
            }
            return params.name;
          },
        },
        geo: {
          map: isChina ? "china" : "world",
          roam: true,
          zoom: prevGeo ? prevGeo.zoom : isChina ? 1.22 : 1.35,
          center: prevGeo ? prevGeo.center : isChina ? [104.5, 35.8] : [65, 28],
          itemStyle: {
            areaColor: "#111f38",
            borderColor: "rgba(100, 150, 225, 0.28)",
            borderWidth: 0.9,
          },
          emphasis: {
            itemStyle: { areaColor: "#172b4d" },
            label: { show: false },
          },
        },
        series: [
          { name: "航线底线", type: "lines", coordinateSystem: "geo", zlevel: 1, data: activeLines },
          {
            name: "动态航班流",
            type: "lines",
            coordinateSystem: "geo",
            zlevel: 2,
            effect: { show: true, constantSpeed: 35, symbol: "arrow", symbolSize: 5, trailLength: 0.25 },
            data: effectLines,
          },
          { name: "机场节点", type: "scatter", coordinateSystem: "geo", zlevel: 3, data: scatterData },
        ],
      },
      true
    );

    updateInspectorPanel(routes);
  }

  function updateInspectorPanel(filteredRoutes) {
    const statsEl = document.getElementById("inspectorStats");
    const noteEl = document.getElementById("inspectorNote");
    const listEl = document.getElementById("inspectorRouteList");

    if (state.selectedAirport !== "ALL" && hubByIata[state.selectedAirport]) {
      const h = hubByIata[state.selectedAirport];
      const sign = h.pax_chg_2026_vs_2019_pct > 0 ? "+" : "";
      const icSign = h.intercontinental_delta > 0 ? "+" : "";
      statsEl.innerHTML = `
        <div class="stat-mini">
          <div class="lbl">2019 → 2026E 吞吐量</div>
          <div class="val">${h.pax_2019_wan} → ${h.pax_2026e_wan}万</div>
        </div>
        <div class="stat-mini">
          <div class="lbl">7年总客流增幅</div>
          <div class="val" style="color:${h.pax_chg_2026_vs_2019_pct >= 0 ? "#34d399" : "#fb7185"}">${sign}${h.pax_chg_2026_vs_2019_pct}%</div>
        </div>
        <div class="stat-mini">
          <div class="lbl">国际客流占比变化</div>
          <div class="val">${h.intl_share_2019_pct}% → ${h.intl_share_2026_pct}%</div>
        </div>
        <div class="stat-mini">
          <div class="lbl">洲际直飞航点消长</div>
          <div class="val" style="color:${h.intercontinental_delta >= 0 ? "#38bdf8" : "#fb7185"}">${h.intercontinental_dests_2019} → ${h.intercontinental_dests_2026} (${icSign}${h.intercontinental_delta})</div>
        </div>
      `;
      const fls = flightsByAirport[h.iata] || [];
      const flBadges = fls.length
        ? `<div style="margin-top:6px;color:#fcd34d;font-size:0.76rem"><b>关联标志航班：</b>${fls.map((f) => `${f.flight_no.split("/")[0].trim()}(${f.evolution_tag})`).join(" · ")}</div>`
        : "";
      noteEl.innerHTML = `<strong>【${h.name_cn} · ${h.archetype}】</strong><br/>${h.analysis_note}${flBadges}`;
    } else {
      const tot19 = filteredRoutes.reduce((s, r) => s + r.weekly_flights_2019, 0);
      const tot26 = filteredRoutes.reduce((s, r) => s + r.weekly_flights_2026, 0);
      const suspended = filteredRoutes.filter((r) => r.weekly_flights_2019 > 0 && r.weekly_flights_2026 === 0).length;
      const newlyOpened = filteredRoutes.filter((r) => r.weekly_flights_2019 === 0 && r.weekly_flights_2026 > 0).length;
      const pct = tot19 > 0 ? (((tot26 - tot19) / tot19) * 100).toFixed(1) : "100.0";
      statsEl.innerHTML = `
        <div class="stat-mini">
          <div class="lbl">当前筛选代表航线数</div>
          <div class="val">${filteredRoutes.length} 条</div>
        </div>
        <div class="stat-mini">
          <div class="lbl">样本周航班量变化</div>
          <div class="val" style="color:${tot26 >= tot19 ? "#34d399" : "#fb7185"}">${tot19} → ${tot26} (${pct >= 0 ? "+" : ""}${pct}%)</div>
        </div>
        <div class="stat-mini">
          <div class="lbl">2026彻底断流/归零</div>
          <div class="val" style="color:#fb7185">${suspended} 条</div>
        </div>
        <div class="stat-mini">
          <div class="lbl">全新开辟/转场崛起</div>
          <div class="val" style="color:#34d399">${newlyOpened} 条</div>
        </div>
      `;
      const catLabel = CATEGORY_META[state.category] ? CATEGORY_META[state.category].label : "全部航线";
      noteEl.innerHTML = `<strong>【当前视图：${catLabel}】</strong><br/>悬停航线可查看具体航班号与2019→2026执飞机型；点击机场节点可同步穿透下方“18座重点机场深度解剖舱”。`;
    }

    const sorted = [...filteredRoutes].sort(
      (a, b) => Math.abs(b.weekly_delta) - Math.abs(a.weekly_delta)
    );
    listEl.innerHTML = sorted
      .map((r) => {
        const isZero = r.weekly_flights_2019 > 0 && r.weekly_flights_2026 === 0;
        const badgeColor = isZero ? "#ef4444" : r.weekly_delta >= 0 ? "#10b981" : "#f59e0b";
        const fl = findMatchingFlightBenchmark(r.origin_iata, r.dest_iata);
        const flTag = fl ? ` <span style="color:#93c5fd">[${fl.flight_no.split("/")[0].trim()}]</span>` : "";
        const deltaTxt =
          r.weekly_flights_2019 === 0
            ? `新开 +${r.weekly_flights_2026}班/周`
            : isZero
            ? `停航归零 (-${r.weekly_flights_2019}班)`
            : `${r.weekly_delta > 0 ? "+" : ""}${r.pct_change}% (${r.weekly_flights_2019}→${r.weekly_flights_2026}班)`;
        return `
          <div class="route-mini-item" data-orig="${r.origin_iata}">
            <div class="rmi-top">
              <span>${r.origin_name} ⇄ ${r.dest_name}${flTag}</span>
              <span style="color:${badgeColor};font-size:0.75rem">${deltaTxt}</span>
            </div>
            <div class="rmi-sub">${r.category} · ${r.distance_km}km · ${r.note}</div>
          </div>
        `;
      })
      .join("");

    listEl.querySelectorAll(".route-mini-item").forEach((el) => {
      el.addEventListener("click", () => {
        const code = el.getAttribute("data-orig");
        if (hubByIata[code]) {
          selectAirportAndSyncDive(code);
        }
      });
    });
  }

  // 18-Airport Deep Dive Explorer
  function initDeepDiveExplorer() {
    const dives = DATA.airport_deep_dives || [];
    const navEl = document.getElementById("diveNavPills");
    navEl.innerHTML = dives
      .map(
        (d, idx) =>
          `<button class="dive-pill ${idx === 0 ? "active" : ""}" data-diveidx="${idx}">
            ${d.order}. ${d.name.split(" (")[0]} (${d.iata.replace("_VS_", "/")})
          </button>`
      )
      .join("");

    navEl.querySelectorAll(".dive-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = parseInt(btn.getAttribute("data-diveidx"), 10);
        state.activeDiveIndex = idx;
        renderDeepDiveCard();
        // Also highlight primary airport on map if single IATA
        const primaryIata = dives[idx].iata.split("_VS_")[0];
        if (hubByIata[primaryIata]) {
          state.selectedAirport = primaryIata;
          document.getElementById("airportSelect").value = primaryIata;
          renderMap(true);
        }
      });
    });

    renderDeepDiveCard();
  }

  function renderDeepDiveCard() {
    const dives = DATA.airport_deep_dives || [];
    if (!dives.length) return;
    const d = dives[state.activeDiveIndex] || dives[0];

    document.querySelectorAll(".dive-pill").forEach((b, i) => {
      b.classList.toggle("active", i === state.activeDiveIndex);
    });

    const container = document.getElementById("diveCardContainer");
    container.innerHTML = `
      <div class="dive-card-top">
        <div class="dive-title-box">
          <div class="dive-group-tag">${d.group}</div>
          <h4>#${d.order} · ${d.name} (${d.iata.replace("_VS_", " vs ")})</h4>
          <div class="dive-headline">${d.headline}</div>
        </div>
        <div class="dive-metrics-badge">${d.metrics_snapshot}</div>
      </div>

      <div class="dive-body-grid">
        <div class="dive-flights-box">
          <h5>✈️ 具体标志性航班号与执飞机型演变实录 (2019 → 2026)</h5>
          <ul class="dive-flights-list">
            ${d.flights_and_aircraft.map((item) => `<li>${item}</li>`).join("")}
          </ul>
        </div>
        <div class="dive-qa-stack">
          <div class="dive-qa-item">
            <h5>🔍 怎么回事？（现场真实图景）</h5>
            <p>${d.what_happened}</p>
          </div>
          <div class="dive-qa-item">
            <h5>⚙️ 本质原因是什么？（底层物理与政策机制）</h5>
            <p>${d.root_cause}</p>
          </div>
          <div class="dive-qa-item" style="border-color:rgba(16,185,129,0.35)">
            <h5 style="color:#6ee7b7">🧭 怎么理解？（战略坐标与出路）</h5>
            <p>${d.how_to_understand}</p>
          </div>
        </div>
      </div>
    `;
  }

  function selectAirportAndSyncDive(iata) {
    state.selectedAirport = iata;
    const sel = document.getElementById("airportSelect");
    if (hubByIata[iata]) sel.value = iata;
    else sel.value = "ALL";

    if (iata !== "ALL" && DATA.airport_deep_dives) {
      const matchIdx = DATA.airport_deep_dives.findIndex(
        (d) => d.iata === iata || d.iata.split("_VS_").includes(iata)
      );
      if (matchIdx >= 0) {
        state.activeDiveIndex = matchIdx;
        renderDeepDiveCard();
      }
    }
    renderMap(true);
    if (state.tableTab === "linked4d") renderDataTable();
  }

  // Chart 1: Fleet & Aircraft Type Evolution (2019 vs 2026)
  function renderFleetChart() {
    const fleet = [...(DATA.fleet || [])].reverse();
    const shortLabels = fleet.map((f) => f.aircraft_family.split(" (")[0]);

    chartFleet.setOption({
      tooltip: {
        trigger: "axis",
        axisPointer: { type: "shadow" },
        backgroundColor: "rgba(9, 17, 32, 0.96)",
        borderColor: "rgba(56, 189, 248, 0.4)",
        textStyle: { color: "#f1f5f9", fontSize: 12 },
        formatter: (params) => {
          const f = fleet[params[0].dataIndex];
          const sign = f.delta >= 0 ? "+" : "";
          return `
            <div style="max-width:330px;white-space:normal;line-height:1.6">
              <div style="font-weight:700;color:#7dd3fc">${f.aircraft_family} (${f.seat_class})</div>
              <div>在册规模：2019年 <b>${f.cn_fleet_2019}架</b> → 2026年 <b>${f.cn_fleet_2026}架 (${sign}${f.delta}架)</b></div>
              <div style="margin-top:4px"><b>2019任务：</b>${f.typical_2019_missions}</div>
              <div><b>2026角色：</b><span style="color:#6ee7b7">${f.typical_2026_missions}</span></div>
              <div style="margin-top:4px;color:#fcd34d;font-size:11.3px">${f.economic_logic}</div>
            </div>
          `;
        },
      },
      legend: {
        data: ["2019年在册机队(架)", "2026年在册机队(架)"],
        textStyle: { color: "#cbd5e1", fontSize: 11.5 },
        top: 0,
      },
      grid: { left: 155, right: 42, top: 30, bottom: 26 },
      xAxis: {
        type: "value",
        axisLabel: { color: "#94a3b8" },
        splitLine: { lineStyle: { color: "rgba(100,145,215,0.12)" } },
      },
      yAxis: {
        type: "category",
        data: shortLabels,
        axisLabel: { color: "#e2e8f0", fontSize: 11.2 },
      },
      series: [
        {
          name: "2019年在册机队(架)",
          type: "bar",
          itemStyle: { color: "rgba(148, 163, 184, 0.55)" },
          data: fleet.map((f) => f.cn_fleet_2019),
        },
        {
          name: "2026年在册机队(架)",
          type: "bar",
          itemStyle: {
            color: (p) => {
              const f = fleet[p.dataIndex];
              if (f.delta <= -3) return "#f43f5e";
              if (f.delta >= 45) return "#10b981";
              return "#38bdf8";
            },
            borderRadius: [0, 4, 4, 0],
          },
          label: {
            show: true,
            position: "right",
            formatter: (p) => {
              const f = fleet[p.dataIndex];
              return `${f.cn_fleet_2026} (${f.delta >= 0 ? "+" : ""}${f.delta})`;
            },
            color: "#e2e8f0",
            fontSize: 10.5,
          },
          data: fleet.map((f) => f.cn_fleet_2026),
        },
      ],
    });
  }

  // Chart 2: Macro Scissors
  function renderScissorsChart() {
    const items = [
      { name: "冬春国际全货运航班/周", val: 162.1 },
      { name: "夏秋国内客运计划时刻/周", val: 35.7 },
      { name: "境内航司通航国家数", val: 23.6 },
      { name: "全国机场总旅客吞吐量", val: 14.8 },
      { name: "境内航司国际客运量", val: 12.0 },
      { name: "境内航司通航海外城市数", val: -8.5 },
      { name: "冬春国际客运计划航班/周", val: -8.6 },
      { name: "全国机场国际旅客吞吐量", val: -11.6 },
      { name: "港澳台地区运输起降架次", val: -22.4 },
      { name: "北京首都机场单场客流量", val: -25.8 },
      { name: "国际航线外国航司执飞量", val: -34.2 },
      { name: "成都双流机场单场客流量", val: -40.4 },
      { name: "非3+7二线机场洲际航点数", val: -49.2 },
      { name: "中美直飞定期客运航班量", val: -71.0 },
    ].reverse();

    chartScissors.setOption({
      tooltip: {
        trigger: "axis",
        axisPointer: { type: "shadow" },
        backgroundColor: "rgba(9, 17, 32, 0.95)",
        borderColor: "rgba(56, 189, 248, 0.4)",
        textStyle: { color: "#f1f5f9" },
        formatter: (p) => `<b>${p[0].name}</b><br/>2026 vs 2019：<b>${p[0].value > 0 ? "+" : ""}${p[0].value}%</b>`,
      },
      grid: { left: 168, right: 48, top: 14, bottom: 28 },
      xAxis: {
        type: "value",
        axisLabel: { color: "#94a3b8", formatter: "{value}%" },
        splitLine: { lineStyle: { color: "rgba(100,145,215,0.12)" } },
      },
      yAxis: {
        type: "category",
        data: items.map((i) => i.name),
        axisLabel: { color: "#e2e8f0", fontSize: 11.2 },
      },
      series: [
        {
          type: "bar",
          data: items.map((i) => ({
            value: i.val,
            itemStyle: {
              color: i.val >= 0 ? "#10b981" : "#f43f5e",
              borderRadius: i.val >= 0 ? [0, 5, 5, 0] : [5, 0, 0, 5],
            },
          })),
          label: {
            show: true,
            position: "right",
            formatter: (p) => `${p.value > 0 ? "+" : ""}${p.value}%`,
            color: "#cbd5e1",
            fontSize: 10.8,
          },
        },
      ],
    });
  }

  // Chart 3: 12 International Corridors
  function renderCorridorsChart() {
    const sorted = [...DATA.corridors].sort(
      (a, b) => a.recovery_pct_2026_vs_2019 - b.recovery_pct_2026_vs_2019
    );

    chartCorridors.setOption({
      tooltip: {
        trigger: "axis",
        axisPointer: { type: "shadow" },
        backgroundColor: "rgba(9, 17, 32, 0.95)",
        borderColor: "rgba(56, 189, 248, 0.4)",
        textStyle: { color: "#f1f5f9", fontSize: 12 },
        formatter: (params) => {
          const c = sorted[params[0].dataIndex];
          return `
            <div style="max-width:300px;white-space:normal;line-height:1.6">
              <div style="font-weight:700;color:#7dd3fc">${c.corridor} (${c.status_tag})</div>
              <div>2026 航班恢复率(2019=100%)：<b>${c.recovery_pct_2026_vs_2019}%</b></div>
              <div>周客运航班：2019年 <b>${c.weekly_pax_flights_2019}班</b> → 2026年 <b>${c.weekly_pax_flights_2026}班</b></div>
              <div>中方航司份额：2019年 <b>${c.cn_carrier_share_2019_pct}%</b> → 2026年 <b>${c.cn_carrier_share_2026_pct}%</b></div>
              <div style="margin-top:4px;color:#cbd5e1;font-size:11.5px">${c.key_drivers}</div>
            </div>
          `;
        },
      },
      legend: {
        data: ["2026航班恢复率(2019=100%)", "2026中方航司份额(%)"],
        textStyle: { color: "#cbd5e1", fontSize: 11.5 },
        top: 0,
      },
      grid: { left: 185, right: 45, top: 32, bottom: 28 },
      xAxis: {
        type: "value",
        max: 410,
        axisLabel: { color: "#94a3b8", formatter: "{value}%" },
        splitLine: { lineStyle: { color: "rgba(100,145,215,0.12)" } },
      },
      yAxis: {
        type: "category",
        data: sorted.map((c) => c.corridor),
        axisLabel: { color: "#e2e8f0", fontSize: 11.2 },
      },
      series: [
        {
          name: "2026航班恢复率(2019=100%)",
          type: "bar",
          data: sorted.map((c) => {
            const v = c.recovery_pct_2026_vs_2019;
            let col = "#38bdf8";
            if (v >= 110) col = "#10b981";
            else if (v >= 85) col = "#38bdf8";
            else if (v >= 55) col = "#f59e0b";
            else col = "#ef4444";
            return { value: v, itemStyle: { color: col, borderRadius: [0, 4, 4, 0] } };
          }),
          markLine: {
            silent: true,
            symbol: "none",
            lineStyle: { color: "#facc15", type: "dashed", width: 1.5 },
            label: { formatter: "2019基准(100%)", color: "#facc15", fontSize: 10.5 },
            data: [{ xAxis: 100 }],
          },
          label: { show: true, position: "right", formatter: "{c}%", color: "#e2e8f0", fontSize: 10.8 },
        },
        {
          name: "2026中方航司份额(%)",
          type: "scatter",
          symbolSize: 9,
          itemStyle: { color: "#facc15", borderColor: "#0f172a", borderWidth: 1.5 },
          data: sorted.map((c) => c.cn_carrier_share_2026_pct),
        },
      ],
    });
  }

  // Chart 4: Multi-view Hub Pax / Intercontinental / Distance-HSR
  function renderHubsChart() {
    if (state.hubChartMode === "pax") {
      const topHubs = [...DATA.hubs]
        .filter((h) => h.pax_2026e_wan >= 1900)
        .sort((a, b) => a.pax_2026e_wan - b.pax_2026e_wan);

      chartHubs.setOption(
        {
          tooltip: {
            trigger: "axis",
            axisPointer: { type: "shadow" },
            backgroundColor: "rgba(9, 17, 32, 0.95)",
            borderColor: "rgba(56, 189, 248, 0.4)",
            textStyle: { color: "#f1f5f9", fontSize: 12 },
            formatter: (params) => {
              const h = topHubs[params[0].dataIndex];
              const s = h.pax_chg_2026_vs_2019_pct > 0 ? "+" : "";
              return `<b>${h.name_cn} (${h.iata})</b><br/>2019：<b>${h.pax_2019_wan}万</b> → 2026E：<b>${h.pax_2026e_wan}万 (${s}${h.pax_chg_2026_vs_2019_pct}%)</b><br/><span style="color:#94a3b8">${h.analysis_note}</span>`;
            },
          },
          legend: {
            data: ["2019年旅客吞吐量(万人次)", "2026E旅客吞吐量(万人次)"],
            textStyle: { color: "#cbd5e1", fontSize: 11.5 },
            top: 0,
          },
          grid: { left: 95, right: 35, top: 30, bottom: 26 },
          xAxis: {
            type: "value",
            axisLabel: { color: "#94a3b8" },
            splitLine: { lineStyle: { color: "rgba(100,145,215,0.12)" } },
          },
          yAxis: {
            type: "category",
            data: topHubs.map((h) => h.name_cn),
            axisLabel: { color: "#e2e8f0", fontSize: 10.4 },
          },
          series: [
            {
              name: "2019年旅客吞吐量(万人次)",
              type: "bar",
              itemStyle: { color: "rgba(148, 163, 184, 0.55)" },
              data: topHubs.map((h) => h.pax_2019_wan),
            },
            {
              name: "2026E旅客吞吐量(万人次)",
              type: "bar",
              itemStyle: {
                color: (p) => {
                  const h = topHubs[p.dataIndex];
                  if (h.pax_chg_2026_vs_2019_pct >= 25) return "#10b981";
                  if (h.pax_chg_2026_vs_2019_pct < 0) return "#f43f5e";
                  return "#38bdf8";
                },
              },
              data: topHubs.map((h) => h.pax_2026e_wan),
            },
          ],
        },
        true
      );
    } else if (state.hubChartMode === "intercont") {
      const icHubs = [...DATA.hubs]
        .filter((h) => h.intercontinental_dests_2019 > 0 || h.intercontinental_dests_2026 > 0)
        .sort((a, b) => a.intercontinental_delta - b.intercontinental_delta);

      chartHubs.setOption(
        {
          tooltip: {
            trigger: "axis",
            axisPointer: { type: "shadow" },
            backgroundColor: "rgba(9, 17, 32, 0.95)",
            borderColor: "rgba(56, 189, 248, 0.4)",
            textStyle: { color: "#f1f5f9", fontSize: 12 },
            formatter: (params) => {
              const h = icHubs[params[0].dataIndex];
              return `<b>${h.name_cn} (${h.hub_tier_2026})</b><br/>洲际直飞航点：2019年 <b>${h.intercontinental_dests_2019}个</b> → 2026年 <b>${h.intercontinental_dests_2026}个 (${h.intercontinental_delta >= 0 ? "+" : ""}${h.intercontinental_delta})</b>`;
            },
          },
          legend: {
            data: ["2019洲际直飞航点数", "2026洲际直飞航点数"],
            textStyle: { color: "#cbd5e1", fontSize: 11.5 },
            top: 0,
          },
          grid: { left: 95, right: 35, top: 30, bottom: 26 },
          xAxis: {
            type: "value",
            axisLabel: { color: "#94a3b8" },
            splitLine: { lineStyle: { color: "rgba(100,145,215,0.12)" } },
          },
          yAxis: {
            type: "category",
            data: icHubs.map((h) => h.name_cn),
            axisLabel: { color: "#e2e8f0", fontSize: 10.6 },
          },
          series: [
            {
              name: "2019洲际直飞航点数",
              type: "bar",
              itemStyle: { color: "rgba(148, 163, 184, 0.55)" },
              data: icHubs.map((h) => h.intercontinental_dests_2019),
            },
            {
              name: "2026洲际直飞航点数",
              type: "bar",
              itemStyle: {
                color: (p) => (icHubs[p.dataIndex].intercontinental_delta >= 0 ? "#10b981" : "#f43f5e"),
              },
              data: icHubs.map((h) => h.intercontinental_dests_2026),
            },
          ],
        },
        true
      );
    } else {
      const bands = DATA.distance_bands;
      chartHubs.setOption(
        {
          tooltip: {
            trigger: "axis",
            backgroundColor: "rgba(9, 17, 32, 0.95)",
            borderColor: "rgba(56, 189, 248, 0.4)",
            textStyle: { color: "#f1f5f9", fontSize: 12 },
            formatter: (params) => {
              const b = bands[params[0].dataIndex];
              return `<div style="max-width:290px;white-space:normal"><b>${b.distance_band}</b> (高铁 ${b.hsr_travel_time})<br/>占比：${b.share_2019_pct}% → <b>${b.share_2026_pct}%</b> | 航班变化：<b>${b.flights_chg_2026_vs_2019_pct > 0 ? "+" : ""}${b.flights_chg_2026_vs_2019_pct}%</b><br/>${b.dominant_trend}</div>`;
            },
          },
          legend: {
            data: ["2019占比(%)", "2026占比(%)", "航班绝对增幅(%)"],
            textStyle: { color: "#cbd5e1", fontSize: 11.5 },
            top: 0,
          },
          grid: { left: 46, right: 50, top: 38, bottom: 48 },
          xAxis: {
            type: "category",
            data: bands.map((b) => b.distance_band.replace(" (", "\n(")),
            axisLabel: { color: "#e2e8f0", fontSize: 10.6, interval: 0 },
          },
          yAxis: [
            {
              type: "value",
              axisLabel: { color: "#94a3b8", formatter: "{value}%" },
              splitLine: { lineStyle: { color: "rgba(100,145,215,0.12)" } },
            },
            {
              type: "value",
              axisLabel: { color: "#facc15", formatter: "{value}%" },
              splitLine: { show: false },
            },
          ],
          series: [
            {
              name: "2019占比(%)",
              type: "bar",
              itemStyle: { color: "rgba(148, 163, 184, 0.55)" },
              data: bands.map((b) => b.share_2019_pct),
            },
            {
              name: "2026占比(%)",
              type: "bar",
              itemStyle: { color: "#38bdf8" },
              data: bands.map((b) => b.share_2026_pct),
            },
            {
              name: "航班绝对增幅(%)",
              type: "line",
              yAxisIndex: 1,
              symbolSize: 8,
              lineStyle: { color: "#facc15", width: 2.6 },
              itemStyle: { color: "#facc15" },
              data: bands.map((b) => b.flights_chg_2026_vs_2019_pct),
            },
          ],
        },
        true
      );
    }
  }

  // Data Table Explorer (4 Tabs!)
  function renderDataTable() {
    const thead = document.getElementById("dataTableHead");
    const tbody = document.getElementById("dataTableBody");
    const q = state.searchQuery.trim().toLowerCase();

    if (state.tableTab === "linked4d") {
      thead.innerHTML = `
        <tr>
          <th>机场 (梯队)</th>
          <th>航司 (性质)</th>
          <th>通航目的地 (范围)</th>
          <th>2019→2026 状态</th>
          <th>2019执飞机型(OpenFlights实测)</th>
          <th>2026执飞机型映射</th>
          <th>四要素演进归类</th>
        </tr>
      `;
      const all4d = DATA.linked_4d_intl || [];
      const filtered = all4d.filter((r) => {
        if (state.selectedAirport !== "ALL" && r.ap !== state.selectedAirport) return false;
        if (!q) return true;
        return (
          r.ap.toLowerCase().includes(q) ||
          r.ap_cn.toLowerCase().includes(q) ||
          r.tier.toLowerCase().includes(q) ||
          r.al.toLowerCase().includes(q) ||
          r.dst.toLowerCase().includes(q) ||
          r.st.toLowerCase().includes(q) ||
          r.ac19.toLowerCase().includes(q) ||
          r.ac26.toLowerCase().includes(q) ||
          r.sh.toLowerCase().includes(q)
        );
      });
      const displayRows = filtered.slice(0, 350);
      tbody.innerHTML =
        displayRows
          .map((r) => {
            const isDrop = r.st.includes("Dropped");
            const isAdd = r.st.includes("Added");
            const col = isDrop ? "#fb7185" : isAdd ? "#34d399" : "#38bdf8";
            return `
              <tr>
                <td><b>${r.ap_cn}</b> (<code>${r.ap}</code>)<br/><span style="color:#94a3b8;font-size:0.73rem">${r.tier}</span></td>
                <td><b>${r.al}</b><br/><span style="color:#94a3b8;font-size:0.73rem">${r.al_t}</span></td>
                <td><b>${r.dst}</b><br/><span style="color:#94a3b8;font-size:0.73rem">${r.sc}</span></td>
                <td><span class="pill" style="background:rgba(56,189,248,0.12);color:${col}">${r.st}</span></td>
                <td><code>${r.ac19}</code></td>
                <td style="color:${isDrop ? "#fda4af" : "#e2e8f0"}"><code>${r.ac26}</code></td>
                <td style="color:#cbd5e1">${r.sh}</td>
              </tr>
            `;
          })
          .join("") +
        (filtered.length > 350
          ? `<tr><td colspan="7" style="text-align:center;color:#94a3b8">当前匹配 ${filtered.length} 条记录（已展示前 350 条，请在搜索框输入机场代码如 PVG / NKG / HFE 或航司/城市精准筛选）</td></tr>`
          : "");
    } else if (state.tableTab === "flights") {
      thead.innerHTML = `
        <tr>
          <th>代表航班号</th>
          <th>承运航司</th>
          <th>航线 (代码)</th>
          <th>2019年执飞机型与排班</th>
          <th>2026年执飞机型与现状</th>
          <th>周频(19→26)</th>
          <th>演进标签</th>
          <th>底层航空经济学解剖</th>
        </tr>
      `;
      const rows = (DATA.flights || []).filter((fl) => {
        if (!q) return true;
        return JSON.stringify(fl).toLowerCase().includes(q);
      });
      tbody.innerHTML = rows
        .map((fl) => {
          const isZero = fl.freq_2026_wk === 0;
          const col = isZero ? "#fb7185" : fl.freq_2026_wk >= fl.freq_2019_wk ? "#34d399" : "#fbbf24";
          return `
            <tr>
              <td><code style="color:#7dd3fc;font-weight:700">${fl.flight_no}</code></td>
              <td>${fl.airline}</td>
              <td><b>${fl.route_cn}</b><br/><span style="color:#94a3b8;font-size:0.74rem">${fl.route_iata}</span></td>
              <td>${fl.aircraft_2019}</td>
              <td style="color:${isZero ? "#fda4af" : "#e2e8f0"};font-weight:600">${fl.aircraft_2026}</td>
              <td style="color:${col};font-weight:700">${fl.freq_2019_wk} → ${fl.freq_2026_wk}</td>
              <td><span class="pill" style="background:rgba(56,189,248,0.14);color:${col}">${fl.evolution_tag}</span></td>
              <td style="color:#cbd5e1;max-width:360px">${fl.mechanism}</td>
            </tr>
          `;
        })
        .join("");
    } else if (state.tableTab === "fleet") {
      thead.innerHTML = `
        <tr>
          <th>机型谱系</th>
          <th>座级/载重</th>
          <th>2019在册(约)</th>
          <th>2026在册(约)</th>
          <th>7年净变化</th>
          <th>2019典型执飞任务</th>
          <th>2026角色与航线迁移</th>
          <th>机型经济性逻辑</th>
        </tr>
      `;
      const rows = (DATA.fleet || []).filter((f) => !q || JSON.stringify(f).toLowerCase().includes(q));
      tbody.innerHTML = rows
        .map((f) => {
          const col = f.delta < 0 ? "#fb7185" : f.delta >= 40 ? "#34d399" : "#38bdf8";
          return `
            <tr>
              <td><b>${f.aircraft_family}</b></td>
              <td>${f.seat_class}</td>
              <td>${f.cn_fleet_2019} 架</td>
              <td><b>${f.cn_fleet_2026} 架</b></td>
              <td style="color:${col};font-weight:700">${f.delta >= 0 ? "+" : ""}${f.delta} 架</td>
              <td style="max-width:250px">${f.typical_2019_missions}</td>
              <td style="max-width:280px;color:#e2e8f0">${f.typical_2026_missions}</td>
              <td style="max-width:280px;color:#cbd5e1">${f.economic_logic}</td>
            </tr>
          `;
        })
        .join("");
    } else if (state.tableTab === "routes") {
      thead.innerHTML = `
        <tr>
          <th>航线代码</th>
          <th>始发 ⇄ 到达</th>
          <th>范围</th>
          <th>演进类别</th>
          <th>大圆航距</th>
          <th>2019周频</th>
          <th>2026周频</th>
          <th>净增减</th>
          <th>变化率</th>
          <th>变化机制解析</th>
        </tr>
      `;
      const rows = DATA.routes.filter((r) => !q || JSON.stringify(r).toLowerCase().includes(q));
      tbody.innerHTML = rows
        .map((r) => {
          const isTerm = r.weekly_flights_2019 > 0 && r.weekly_flights_2026 === 0;
          const col = isTerm ? "#fb7185" : r.weekly_delta >= 0 ? "#34d399" : "#fbbf24";
          const pctStr = r.weekly_flights_2019 === 0 ? "全新开航" : `${r.pct_change > 0 ? "+" : ""}${r.pct_change}%`;
          return `
            <tr>
              <td><code>${r.origin_iata}-${r.dest_iata}</code></td>
              <td><b>${r.origin_name} ⇄ ${r.dest_name}</b></td>
              <td>${r.scope}</td>
              <td><span class="pill" style="background:rgba(56,189,248,0.13);color:#bae6fd">${r.category}</span></td>
              <td>${r.distance_km} km</td>
              <td>${r.weekly_flights_2019}</td>
              <td><b>${r.weekly_flights_2026}</b></td>
              <td style="color:${col};font-weight:700">${r.weekly_delta > 0 ? "+" : ""}${r.weekly_delta}</td>
              <td style="color:${col};font-weight:700">${pctStr}</td>
              <td style="color:#cbd5e1;max-width:400px">${r.note}</td>
            </tr>
          `;
        })
        .join("");
    } else {
      thead.innerHTML = `
        <tr>
          <th>IATA</th>
          <th>机场名称</th>
          <th>2026国家枢纽定位</th>
          <th>2019吞吐(万)</th>
          <th>2025实绩(万)</th>
          <th>2026E吞吐(万)</th>
          <th>7年增幅</th>
          <th>国际占比(19→26)</th>
          <th>洲际航点(19→26)</th>
          <th>高铁竞争</th>
          <th>结构演进诊断</th>
        </tr>
      `;
      const rows = DATA.hubs.filter((h) => !q || JSON.stringify(h).toLowerCase().includes(q));
      tbody.innerHTML = rows
        .map((h) => {
          const col = h.pax_chg_2026_vs_2019_pct >= 0 ? "#34d399" : "#fb7185";
          const icCol = h.intercontinental_delta >= 0 ? "#38bdf8" : "#fb7185";
          return `
            <tr>
              <td><code>${h.iata}</code></td>
              <td><b>${h.name_cn}</b></td>
              <td>${h.hub_tier_2026}</td>
              <td>${h.pax_2019_wan}</td>
              <td>${h.pax_2025_wan}</td>
              <td><b>${h.pax_2026e_wan}</b></td>
              <td style="color:${col};font-weight:700">${h.pax_chg_2026_vs_2019_pct > 0 ? "+" : ""}${h.pax_chg_2026_vs_2019_pct}%</td>
              <td>${h.intl_share_2019_pct}% → ${h.intl_share_2026_pct}%</td>
              <td style="color:${icCol};font-weight:700">${h.intercontinental_dests_2019} → ${h.intercontinental_dests_2026} (${h.intercontinental_delta >= 0 ? "+" : ""}${h.intercontinental_delta})</td>
              <td>${h.hsr_competition}</td>
              <td style="color:#cbd5e1;max-width:390px"><b>[${h.archetype}]</b> ${h.analysis_note}</td>
            </tr>
          `;
        })
        .join("");
    }
  }

  function initControls() {
    const chipContainer = document.getElementById("categoryChips");
    chipContainer.innerHTML = Object.entries(CATEGORY_META)
      .map(([key, meta]) => {
        const cnt = key === "ALL" ? DATA.routes.length : DATA.routes.filter((r) => r.category === key).length;
        return `
          <button class="chip ${key === "ALL" ? "active" : ""}" data-cat="${key}">
            <span class="chip-dot" style="background:${meta.color}"></span>
            ${meta.label} (${cnt})
          </button>
        `;
      })
      .join("");

    chipContainer.querySelectorAll(".chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.category = btn.getAttribute("data-cat");
        chipContainer.querySelectorAll(".chip").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        if (
          state.mapScope === "china" &&
          ["二线洲际断流线", "北美与日本收缩线", "欧洲领空博弈重构线", "新兴国际暴涨线"].includes(state.category)
        ) {
          setMapScope("world");
          return;
        }
        renderMap(true);
      });
    });

    const sel = document.getElementById("airportSelect");
    DATA.hubs.forEach((h) => {
      const opt = document.createElement("option");
      opt.value = h.iata;
      opt.textContent = `${h.name_cn} (${h.iata}) · ${h.pax_chg_2026_vs_2019_pct >= 0 ? "+" : ""}${h.pax_chg_2026_vs_2019_pct}%`;
      sel.appendChild(opt);
    });
    sel.addEventListener("change", () => {
      selectAirportAndSyncDive(sel.value);
    });

    mapChart.on("click", (params) => {
      if (params.seriesType === "scatter" && params.data && params.data.iata) {
        const code = params.data.iata;
        selectAirportAndSyncDive(state.selectedAirport === code ? "ALL" : code);
      }
    });

    document.querySelectorAll("[data-scope]").forEach((btn) => {
      btn.addEventListener("click", () => setMapScope(btn.getAttribute("data-scope")));
    });

    document.querySelectorAll("[data-year]").forEach((btn) => {
      btn.addEventListener("click", () => {
        stopAutoPlay();
        setYearMode(btn.getAttribute("data-year"));
      });
    });

    const playBtn = document.getElementById("autoPlayBtn");
    playBtn.addEventListener("click", () => {
      if (state.playTimer) {
        stopAutoPlay();
      } else {
        const modes = ["2019", "2026", "diff"];
        let idx = modes.indexOf(state.yearMode);
        playBtn.classList.add("playing");
        playBtn.textContent = "⏸ 暂停动态轮播";
        state.playTimer = setInterval(() => {
          idx = (idx + 1) % modes.length;
          setYearMode(modes[idx]);
        }, 2600);
      }
    });

    document.querySelectorAll("[data-hubmode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.hubChartMode = btn.getAttribute("data-hubmode");
        document.querySelectorAll("[data-hubmode]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        renderHubsChart();
      });
    });

    document.querySelectorAll("[data-tabletab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.tableTab = btn.getAttribute("data-tabletab");
        document.querySelectorAll("[data-tabletab]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        renderDataTable();
      });
    });

    document.getElementById("tableSearchInput").addEventListener("input", (e) => {
      state.searchQuery = e.target.value;
      renderDataTable();
    });

    window.addEventListener("resize", () => {
      mapChart.resize();
      chartFleet.resize();
      chartScissors.resize();
      chartCorridors.resize();
      chartHubs.resize();
    });
  }

  function setMapScope(scope) {
    state.mapScope = scope;
    document.querySelectorAll("[data-scope]").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-scope") === scope);
    });
    renderMap(false);
  }

  function setYearMode(ym) {
    state.yearMode = ym;
    document.querySelectorAll("[data-year]").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-year") === ym);
    });
    renderMap(true);
  }

  function stopAutoPlay() {
    if (state.playTimer) {
      clearInterval(state.playTimer);
      state.playTimer = null;
      const playBtn = document.getElementById("autoPlayBtn");
      playBtn.classList.remove("playing");
      playBtn.textContent = "▶ 自动轮播 (2019 ⇄ 2026 ⇄ Δ)";
    }
  }

  initControls();
  initDeepDiveExplorer();
  renderMap(false);
  renderFleetChart();
  renderScissorsChart();
  renderCorridorsChart();
  renderHubsChart();
  renderDataTable();
})();
