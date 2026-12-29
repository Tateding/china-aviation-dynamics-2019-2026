(function () {
  "use strict";

  const DATA = window.ROUTE_MAP_DATA;
  const I18N_EN = window.I18N_EN || {};
  if (!DATA) {
    alert("未加载到航线数据 route_map_data.js！");
    return;
  }

  const urlLang = new URLSearchParams(window.location.search).get("lang");
  let LANG = (urlLang === "en" || urlLang === "zh") ? urlLang : (localStorage.getItem("aviation_lang") || "en");
  const isEn = () => LANG === "en";
  const trAp = a => isEn() ? (I18N_EN.airports?.[a.iata] || a.name) : a.name;
  const trProv = p => isEn() ? (I18N_EN.provinces?.[p] || p) : p;
  const trCtry = c => isEn() ? (I18N_EN.countries?.[c] || c) : c;
  const trCity = c => isEn() ? (I18N_EN.cities?.[c] || c) : c;
  const trCont = c => isEn() ? (I18N_EN.continents?.[c] || c) : c;
  const trAl = al => isEn() ? (I18N_EN.airlines?.[al] || al) : al;
  const trCat = k => isEn() ? (I18N_EN.categories?.[k] || CAT_NAMES[k]) : CAT_NAMES[k];

  function syncChromeLang() {
    const en = isEn();
    document.documentElement.lang = en ? "en" : "zh-CN";
    document.querySelector(".brand-title").textContent = en ? "China Aviation Route Radar Studio" : "中国民航动态航线雷达工作室";
    document.querySelector(".brand-sub").textContent = en
      ? "86 China Ports × 83 Countries × 193 Overseas Airports × 4F–4C Grades"
      : "86 座国际/口岸机场 × 83 国家/地区 × 193 境外机场 × 4F/4E/4D/4C 等级全量图谱";
    const tabMap = en
      ? { radar86: "✈ 86-Port Radar", diff28: "⇄ 19 vs 26 Diff", pk: "⚔ Dual PK", country: "🌐 83 Countries", global_eu: "🌍 Global & CN-EU", domestic: "🚄 HSR vs Frontier" }
      : { radar86: "✈ 86座口岸全景雷达", diff28: "⇄ 2019 vs 2026 生灭对比", pk: "⚔ 双机场同屏PK", country: "🌐 84国/城反向透视", global_eu: "🌍 中欧绕飞与全球对标", domestic: "🚄 高铁绞杀与边疆" };
    document.querySelectorAll("#mode-tabs .mode-btn").forEach(b => { if (tabMap[b.dataset.mode]) b.textContent = tabMap[b.dataset.mode]; });
    document.getElementById("btn-anim").textContent = en ? (state.animOn ? "Anim:On" : "Anim:Off") : (state.animOn ? "动效:开" : "动效:关");
    document.getElementById("btn-view-world").textContent = en ? "World" : "全球";
    document.getElementById("btn-view-asia").textContent = en ? "Eurasia" : "欧亚";
    document.getElementById("btn-view-china").textContent = en ? "China" : "中国";
    document.getElementById("btn-zen").textContent = document.body.classList.contains("zen-mode") ? (en ? "Panels" : "显示") : (en ? "Full" : "全屏");
    document.getElementById("btn-lang-toggle").textContent = en ? "中文" : "EN";
    document.getElementById("lnk-3d").textContent = en ? "🌐 3D Earth" : "🌐 3D地球";
    document.getElementById("lnk-rep").textContent = en ? "📄 Report" : "📄 总报告";
    document.getElementById("lnk-rep").href = en ? "../report/China_Aviation_2019_vs_2026_Executive_Report_EN.html" : "../report/2019_vs_2026_中国内地民航全维度深度研究总报告.html";
    document.getElementById("lnk-enc").textContent = en ? "📚 Atlas" : "📚 全书";
    document.getElementById("lnk-home").textContent = en ? "🏠 Portal" : "🏠 门户";
    document.querySelector(".hud-tip").textContent = en
      ? "Scroll to zoom · Drag to pan · Click any airport dot or city row to inspect routes"
      : "提示：滚轮无极缩放 · 拖拽平移 · 点击地图任意光点或右侧城市列表即可锁定航线与地理科普";
  }

  // Register offline world & china GeoJSON maps
  const worldGeo = window.WORLD_GEOJSON || window.MAP_WORLD_JSON;
  const chinaGeo = window.CHINA_GEOJSON || window.MAP_CHINA_JSON;
  if (worldGeo) echarts.registerMap("world", worldGeo);
  if (chinaGeo) echarts.registerMap("china", chinaGeo);

  const chart = echarts.init(document.getElementById("map-canvas"), null, { renderer: "canvas" });

  // SVG aircraft icon for animated particles
  const PLANE_PATH = "path://M1705.06,1318.313v-89.254l-319.9-221.799l0.073-208.063c0.521-84.662-26.629-121.796-63.961-121.491c-37.332-0.305-64.482,36.829-63.961,121.491l0.073,208.063l-319.9,221.799v89.254l330.343-157.288l12.238,241.308l-134.449,92.931l0.531,42.034l175.125-42.917l175.125,42.917l0.531-42.034l-134.449-92.931l12.238-241.308L1705.06,1318.313z";

  const CAT_COLORS = {
    "1A": "#3b82f6",
    "1B": "#06b6d4",
    "1C": "#f59e0b",
    "1D": "#a855f7",
    "1E": "#f43f5e",
    "2A": "#10b981",
  };

  const CAT_NAMES = {
    "1A": "1A 真国际枢纽/干线(≥10城)",
    "1B": "1B 区域常态国际(3-9城)",
    "1C": "1C 微弱独苗保牌(1-2城)",
    "1D": "1D 仅港澳台/纯货机(0外客)",
    "1E": "1E 空壳零航班(0境外)",
    "2A": "2A 无名有实口岸(名不带国际)",
  };

  const CONT_COLORS = {
    "东亚": "#38bdf8",
    "东南亚": "#10b981",
    "欧洲": "#60a5fa",
    "欧洲/独联体": "#f59e0b",
    "北亚/远东": "#fbbf24",
    "中亚": "#f59e0b",
    "高加索": "#fb923c",
    "东亚/北亚": "#fcd34d",
    "欧亚交界": "#fbbf24",
    "中东": "#c084fc",
    "跨欧亚/中东": "#c084fc",
    "南亚": "#e879f9",
    "南亚/中亚": "#e879f9",
    "非洲": "#f472b6",
    "北美": "#fb7185",
    "拉美": "#fb7185",
    "大洋洲": "#34d399",
    "港澳台地区": "#f8fafc",
  };

  const apByIata = {};
  DATA.airports.forEach(a => { apByIata[a.iata] = a; });
  const cityByName = {};
  DATA.cities.forEach(c => { cityByName[c.city] = c; });

  // Application State
  const state = {
    mode: "radar86",          // radar86 | diff28 | pk | country | domestic
    animOn: true,
    catFilter: "ALL",
    gradeFilter: "ALL",
    contFilter: "ALL",        // ALL | 东亚 | 东南亚 | 欧洲 | 俄中亚 | 中东非洲 | 美洲澳新 | 港澳台
    diffFilter: "all",        // all | lost | new | retained
    selectedIata: "PVG",
    selectedDiffIata: "PVG",
    pkA: "PVG",
    pkB: "CAN",
    selectedCountry: "韩国",
    selectedCity: null,
    searchQuery: "",
    viewCenter: [105, 33],
    viewZoom: 2.35,
  };

  function matchContBucket(cont, bucket) {
    if (bucket === "ALL") return true;
    if (bucket === "东亚") return cont === "东亚";
    if (bucket === "东南亚") return cont === "东南亚";
    if (bucket === "欧洲") return cont === "欧洲";
    if (bucket === "俄中亚") return ["欧洲/独联体", "北亚/远东", "中亚", "高加索", "东亚/北亚", "欧亚交界"].includes(cont);
    if (bucket === "中东非洲") return ["中东", "跨欧亚/中东", "南亚", "南亚/中亚", "非洲"].includes(cont);
    if (bucket === "美洲澳新") return ["北美", "拉美", "大洋洲"].includes(cont);
    if (bucket === "港澳台") return cont === "港澳台地区";
    return true;
  }

  // DOM References
  const elLeftTitle = document.getElementById("left-title");
  const elLeftCount = document.getElementById("left-count");
  const elLeftSearch = document.getElementById("left-search");
  const elLeftFilters = document.getElementById("left-filters");
  const elLeftList = document.getElementById("left-list");
  const elRightHead = document.getElementById("right-head");
  const elRightBody = document.getElementById("right-body");
  const elLegend = document.getElementById("legend-items");

  function geoBaseOption(mapName, center, zoom) {
    return {
      backgroundColor: "transparent",
      tooltip: {
        trigger: "item",
        confine: true,
        backgroundColor: "rgba(7, 14, 28, 0.94)",
        borderColor: "rgba(56, 189, 248, 0.55)",
        borderWidth: 1,
        padding: [10, 13],
        textStyle: { color: "#f1f5f9", fontSize: 12, lineHeight: 19 },
      },
      geo: {
        map: mapName,
        roam: true,
        center: center,
        zoom: zoom,
        scaleLimit: { min: 1.0, max: 14 },
        itemStyle: {
          areaColor: "#0e1d36",
          borderColor: "#22426e",
          borderWidth: 0.75,
        },
        emphasis: {
          label: { show: false },
          itemStyle: {
            areaColor: "#162d52",
            borderColor: "#38bdf8",
            borderWidth: 1.1,
          },
        },
      },
    };
  }

  function formatLineTooltip(p) {
    const d = p.data;
    if (!d) return "";
    if (d.kind === "route2026") {
      return `
        <div style="font-weight:800;font-size:13px;color:#38bdf8;margin-bottom:4px">
          ✈ ${d.fromName} (${d.fromIata}) ⟶ ${d.city}
        </div>
        <div><strong>目的国家：</strong>${d.country}（${d.cont}）｜ <strong>直线航距：</strong>${d.dist_km.toLocaleString()} km</div>
        <div style="color:#94a3b8;margin:3px 0">${d.geo}</div>
        <div><strong>执飞航司：</strong>${d.airlines.join("、")}</div>
        <div style="color:#7dd3fc"><strong>频次与机型：</strong>${d.freq}</div>
      `;
    }
    if (d.kind === "diffRoute") {
      const tagColor = d.status === "lost" ? "#fb7185" : (d.status === "new" ? "#34d399" : "#60a5fa");
      const tagTxt = d.status === "lost" ? "2019有 → 2026已消失" : (d.status === "new" ? "2026新增爆发航线" : "2019–2026稳健留存");
      return `
        <div style="font-weight:800;font-size:13px;color:${tagColor};margin-bottom:4px">
          ${d.fromName} ⟶ ${d.city} · [${tagTxt}]
        </div>
        <div><strong>目的国家：</strong>${d.country}（${d.cont}）｜ <strong>航距：</strong>${d.dist_km.toLocaleString()} km</div>
        <div style="color:#94a3b8;margin:3px 0">${d.geo}</div>
        <div><strong>2019 执飞航司：</strong>${d.al_2019.length ? d.al_2019.join("、") : "无"}</div>
        <div><strong>2026 执飞航司：</strong>${d.al_2026.length ? d.al_2026.join("、") : "已停飞清零"}</div>
      `;
    }
    if (d.kind === "domestic") {
      return `
        <div style="font-weight:800;font-size:13px;color:#38bdf8;margin-bottom:4px">
          ${d.from_name} ⇄ ${d.to_name}（${d.dist} km）
        </div>
        <div>${d.note}</div>
      `;
    }
    return "";
  }

  function formatPointTooltip(p) {
    const d = p.data;
    if (!d) return "";
    if (d.kind === "cnAirport") {
      const a = apByIata[d.iata];
      return `
        <div style="font-weight:800;font-size:13px;color:#38bdf8;margin-bottom:4px">
          ${a.name} (${a.iata}) · ${a.prov}
        </div>
        <div><strong>对齐分类：</strong>${CAT_NAMES[a.cat]}</div>
        <div><strong>2026境外规模：</strong>外国 ${a.f_cnt} 城 + 港澳台 ${a.r_cnt} 城 ｜ 全货机: ${a.cargo ? "有" : "无"}</div>
        <div style="color:#7dd3fc"><strong>周频量级：</strong>${a.freq_band}</div>
        <div style="color:#94a3b8;margin-top:3px">点击光点立即发射该机场全球动态航线 →</div>
      `;
    }
    if (d.kind === "overseasCity") {
      return `
        <div style="font-weight:800;font-size:13px;color:#34d399;margin-bottom:4px">
          ${d.city} · ${d.country}（${d.cont}）
        </div>
        <div style="color:#cbd5e1;margin-bottom:4px">${d.geo}</div>
        ${d.airlines ? `<div><strong>本机场执飞航司：</strong>${d.airlines.join("、")}</div>` : ""}
        ${d.dist_km ? `<div><strong>飞行距离：</strong>${d.dist_km.toLocaleString()} km</div>` : ""}
      `;
    }
    return p.name || "";
  }

  // =========================================================================
  // MODE 1: 86 AIRPORTS PANORAMIC RADAR
  // =========================================================================
  function renderModeRadar86(keepView) {
    const ap = apByIata[state.selectedIata] || DATA.airports[0];

    const en = isEn();
    // Left panel header & filters
    elLeftTitle.textContent = en ? "86 China Intl & Port Airports" : "全国 86 座国际/口岸机场";
    elLeftSearch.placeholder = en ? "Search airport/IATA/province/grade (PVG, 4F)..." : "搜索机场/三字码/省份/等级，如 PVG、4F、大理...";
    const filterDefs = en
      ? [["ALL", "All(86)"], ["1A", "1A Hubs(25)"], ["1B", "1B Reg(22)"], ["1C", "1C 1-2(21)"], ["1D", "1D HMT/Cargo(5)"], ["1E", "1E Zero(6)"], ["2A", "2A Unnamed(7)"]]
      : [["ALL", "全部(86)"], ["1A", "1A真枢纽(25)"], ["1B", "1B区域(22)"], ["1C", "1C独苗(21)"], ["1D", "1D偏科(5)"], ["1E", "1E空壳(6)"], ["2A", "2A无名有实(7)"]];
    const gradeDefs = [["ALL", en ? "All Grades" : "全等级"], ["4F", "4F"], ["4E", "4E"], ["4D", "4D"], ["4C", "4C"]];
    elLeftFilters.innerHTML =
      filterDefs.map(([k, lbl]) => `<span class="chip ${state.catFilter === k ? "active" : ""}" data-filter="${k}">${lbl}</span>`).join("") +
      gradeDefs.map(([k, lbl]) => `<span class="chip ${state.gradeFilter === k ? "active" : ""}" data-grade="${k}" style="${k !== 'ALL' ? 'border-color:rgba(16,185,129,0.45);color:#6ee7b7' : ''}">${lbl}</span>`).join("");

    const q = state.searchQuery.trim().toLowerCase();
    const filtered = DATA.airports.filter(a => {
      if (state.catFilter !== "ALL" && a.cat !== state.catFilter) return false;
      if (state.gradeFilter !== "ALL" && (a.grade || "4C") !== state.gradeFilter) return false;
      if (!q) return true;
      return (a.name + trAp(a) + a.iata + a.prov + trProv(a.prov) + a.cat + (a.grade || "")).toLowerCase().includes(q);
    });
    elLeftCount.textContent = filtered.length;

    elLeftList.innerHTML = filtered.map(a => `
      <div class="roster-item ${a.iata === ap.iata ? "active" : ""}" data-iata="${a.iata}">
        <div class="ri-left">
          <div class="ri-name">${trAp(a)}</div>
          <div class="ri-sub">${a.iata} · <strong style="color:#7dd3fc">${a.grade || "4C"}</strong> · ${trProv(a.prov)} · ${en ? `Intl ${a.f_cnt} + HMT ${a.r_cnt}${a.cargo ? " +Cargo" : ""}` : `外国${a.f_cnt} + 港澳台${a.r_cnt}${a.cargo ? " +货" : ""}`}</div>
        </div>
        <span class="ri-badge c-${a.cat}">${a.cat}</span>
      </div>
    `).join("");

    // Right panel: Full Airport Dossier
    const ctrySet = new Set(ap.routes.filter(r => r.cont !== "港澳台地区").map(r => r.country));
    elRightHead.innerHTML = `
      <div class="rh-top">
        <span class="ri-badge c-${ap.cat}">${trCat(ap.cat)}</span>
        <span class="rh-code">${ap.iata}</span>
        <span class="rh-code" style="background:rgba(16,185,129,0.22);color:#6ee7b7">${ap.grade || "4C"}${en ? "" : "级"}</span>
      </div>
      <div class="rh-title" style="margin-top:5px">${trAp(ap)}</div>
      <div style="font-size:0.74rem;color:#94a3b8;margin-top:2px">${trProv(ap.prov)} ｜ ${en ? `Named 'International': ${ap.named ? "Yes" : "No (Active Port)"}` : `${ap.pax} ｜ 法定名带国际：${ap.named ? "是" : "否（无名有实口岸）"}`}</div>
      <div class="rh-kpi-grid">
        <div class="kpi-box"><div class="kpi-val">${ctrySet.size} / ${ap.f_cnt}</div><div class="kpi-lbl">${en ? "Foreign Ctry/Cities" : "外国国家 / 城市"}</div></div>
        <div class="kpi-box"><div class="kpi-val">${ap.r_cnt}</div><div class="kpi-lbl">${en ? "HK/Macau/TW" : "港澳台地区"}</div></div>
        <div class="kpi-box"><div class="kpi-val">${ap.cargo ? (en ? "Active" : "常态运行") : (en ? "None" : "无")}</div><div class="kpi-lbl">${en ? "Intl All-Cargo" : "国际全货机"}</div></div>
      </div>
    `;

    // Filter routes by selected continent bucket
    const visibleRoutes = ap.routes.filter(r => matchContBucket(r.cont, state.contFilter));
    const contBuckets = en
      ? [["ALL", `All(${ap.routes.length})`], ["东亚", "East Asia"], ["东南亚", "SE Asia"], ["欧洲", "Europe"], ["俄中亚", "RU/CA"], ["中东非洲", "ME/AF/SA"], ["美洲澳新", "AM/OC"], ["港澳台", "HMT"]]
      : [["ALL", `全部(${ap.routes.length})`], ["东亚", "东亚"], ["东南亚", "东南亚"], ["欧洲", "欧洲"], ["俄中亚", "俄蒙中亚"], ["中东非洲", "中东南亚非"], ["美洲澳新", "美洲澳新"], ["港澳台", "港澳台"]];
    const contBarHtml = ap.routes.length > 0 ? `
      <div class="cont-filter-bar">
        ${contBuckets.map(([k, lbl]) => `<button class="cont-pill ${state.contFilter === k ? "active" : ""}" data-cont="${k}">${lbl}</button>`).join("")}
      </div>
    ` : "";

    // Group routes by Continent -> Country
    const byCont = {};
    visibleRoutes.forEach(r => {
      if (!byCont[r.cont]) byCont[r.cont] = [];
      byCont[r.cont].push(r);
    });

    let routesHtml = "";
    Object.keys(byCont).forEach(cont => {
      const list = byCont[cont];
      routesHtml += `<div class="group-title"><span>${trCont(cont)}</span><span>${list.length} ${en ? "cities" : "城"}</span></div>`;
      list.forEach(r => {
        routesHtml += `
          <div class="city-row" data-lon="${r.coord[0]}" data-lat="${r.coord[1]}">
            <div class="cr-top">
              <span class="cr-city">${trCtry(r.country)} · ${trCity(r.city)}</span>
              <span class="cr-dist">${r.dist_km.toLocaleString()} km</span>
            </div>
            ${en ? "" : `<div class="cr-geo">${r.geo}</div>`}
            <div class="cr-airlines"><strong>${en ? "Carriers:" : "航司："}</strong>${r.airlines.map(trAl).join(en ? ", " : "、")}</div>
            ${en ? "" : `<div class="cr-freq">${r.freq}</div>`}
          </div>
        `;
      });
    });

    if (!ap.routes.length) {
      routesHtml = `<div class="info-card rose"><strong>2026 常态境外航线 = 0：</strong>该机场虽挂牌“国际机场”，但 2026 冬春航季定期时刻表中外国客运、港澳台客运与国际全货机均为零（仅节假日偶发临时包机）。</div>`;
    } else if (!visibleRoutes.length) {
      routesHtml = `<div class="info-card amber">该机场在【${state.contFilter}】区域暂无 2026 定期直飞航点。点击“全部”可恢复显示全部航线。</div>`;
    }

    elRightBody.innerHTML = `
      <div class="info-card"><strong>2026 国际航班频次：</strong>${ap.freq_band}<br/><span style="color:#94a3b8">${ap.freq_detail}</span></div>
      <div class="info-card ${ap.cat === "1E" ? "rose" : (ap.cat === "2A" ? "emerald" : "amber")}">
        <strong>逐座深度解读：</strong>${ap.interp}
        ${ap.note ? `<br/><span style="color:#fcd34d">【口岸/更名备注】${ap.note}</span>` : ""}
      </div>
      ${contBarHtml}
      ${routesHtml}
    `;

    // Legend
    elLegend.innerHTML = [
      ["1A", "1A 真国际枢纽(25)"],
      ["1B", "1B 区域常态(22)"],
      ["1C", "1C 独苗保牌(21)"],
      ["1D", "1D 仅港澳台/货机(5)"],
      ["1E", "1E 空壳零航班(6)"],
      ["2A", "2A 无名有实口岸(7)"],
    ].map(([k, lbl]) => `<span class="leg-item"><span class="leg-dot" style="background:${CAT_COLORS[k]}"></span>${lbl}</span>`).join("");

    // Map Series
    const linesData = visibleRoutes.map(r => ({
      kind: "route2026",
      fromName: ap.name,
      fromIata: ap.iata,
      city: r.city,
      country: r.country,
      cont: r.cont,
      geo: r.geo,
      airlines: r.airlines,
      freq: r.freq,
      dist_km: r.dist_km,
      coords: [ap.coord, r.coord],
      lineStyle: {
        color: CONT_COLORS[r.cont] || "#38bdf8",
        width: visibleRoutes.length > 40 ? 1.15 : 1.75,
        opacity: visibleRoutes.length > 40 ? 0.50 : 0.78,
        curveness: 0.22,
        type: r.cargo ? "dashed" : "solid",
      },
    }));

    const overseasPts = visibleRoutes.map(r => ({
      kind: "overseasCity",
      name: r.city,
      city: r.city,
      country: r.country,
      cont: r.cont,
      geo: r.geo,
      airlines: r.airlines,
      dist_km: r.dist_km,
      value: [r.coord[0], r.coord[1], r.airlines.length],
      itemStyle: { color: CONT_COLORS[r.cont] || "#38bdf8", shadowBlur: 10, shadowColor: CONT_COLORS[r.cont] || "#38bdf8" },
    }));

    const cnPts = DATA.airports.map(a => ({
      kind: "cnAirport",
      name: a.name,
      iata: a.iata,
      value: [a.coord[0], a.coord[1], a.f_cnt],
      symbolSize: a.iata === ap.iata ? 15 : (a.cat === "1A" ? 9 : (a.cat === "1B" ? 7 : 6)),
      itemStyle: {
        color: a.iata === ap.iata ? "#ffffff" : CAT_COLORS[a.cat],
        borderColor: CAT_COLORS[a.cat],
        borderWidth: a.iata === ap.iata ? 3 : 0.5,
        shadowBlur: a.iata === ap.iata ? 18 : 6,
        shadowColor: CAT_COLORS[a.cat],
      },
    }));

    // Auto-frame camera nicely based on route reach
    let center = state.viewCenter;
    let zoom = state.viewZoom;
    if (!keepView) {
      const hasIntercont = ap.routes.some(r => ["欧洲", "北美", "拉美", "非洲", "大洋洲"].includes(r.cont));
      if (hasIntercont) {
        center = [75, 28];
        zoom = 1.45;
      } else if (ap.routes.length > 0) {
        center = [108, 28];
        zoom = 2.65;
      } else {
        center = [ap.coord[0], ap.coord[1]];
        zoom = 4.2;
      }
      state.viewCenter = center;
      state.viewZoom = zoom;
    }

    const opt = geoBaseOption("world", center, zoom);
    opt.series = [
      {
        name: "动态航线",
        type: "lines",
        coordinateSystem: "geo",
        zlevel: 2,
        large: false,
        effect: {
          show: state.animOn && linesData.length > 0,
          period: 5.2,
          trailLength: 0.25,
          symbol: PLANE_PATH,
          symbolSize: linesData.length > 45 ? 9 : 12,
          color: "#ffffff",
        },
        tooltip: { formatter: formatLineTooltip },
        data: linesData,
      },
      {
        name: "境外通航城市",
        type: "scatter",
        coordinateSystem: "geo",
        zlevel: 3,
        symbolSize: 7,
        label: {
          show: overseasPts.length <= 25,
          position: "right",
          formatter: "{b}",
          color: "#e2e8f0",
          fontSize: 10,
          backgroundColor: "rgba(4,9,20,0.65)",
          padding: [1, 4],
          borderRadius: 3,
        },
        tooltip: { formatter: formatPointTooltip },
        data: overseasPts,
      },
      {
        name: "中国86座国际/口岸机场",
        type: "scatter",
        coordinateSystem: "geo",
        zlevel: 4,
        tooltip: { formatter: formatPointTooltip },
        data: cnPts,
      },
      {
        name: "当前选中枢纽",
        type: "effectScatter",
        coordinateSystem: "geo",
        zlevel: 5,
        rippleEffect: { brushType: "stroke", scale: 4.5, period: 3 },
        symbolSize: 13,
        itemStyle: { color: "#38bdf8", shadowBlur: 18, shadowColor: "#38bdf8" },
        label: {
          show: true,
          position: "top",
          formatter: `${ap.name} (${ap.iata})`,
          color: "#ffffff",
          fontWeight: "bold",
          fontSize: 12,
          backgroundColor: "rgba(15, 23, 42, 0.88)",
          borderColor: "#38bdf8",
          borderWidth: 1,
          padding: [3, 7],
          borderRadius: 5,
        },
        tooltip: { formatter: formatPointTooltip },
        data: [{ kind: "cnAirport", name: ap.name, iata: ap.iata, value: [ap.coord[0], ap.coord[1], ap.f_cnt] }],
      },
    ];
    chart.setOption(opt, true);
  }

  // =========================================================================
  // MODE 2: 2019 vs 2026 ROUTE CHURN COMPARISON (28 AIRPORTS)
  // =========================================================================
  function renderModeDiff28(keepView) {
    const diffKeys = Object.keys(DATA.diff_28);
    if (!DATA.diff_28[state.selectedDiffIata]) state.selectedDiffIata = diffKeys[0];
    const iata = state.selectedDiffIata;
    const ap = apByIata[iata] || DATA.airports[0];
    const diff = DATA.diff_28[iata];

    elLeftTitle.textContent = "28座代表机场 19 vs 26 对比";
    elLeftSearch.placeholder = "搜索28座实测机场，如 PVG、合肥、南昌...";
    elLeftFilters.innerHTML = `<span class="chip active">28座全量历史时刻比对库 (10,142条)</span>`;

    const q = state.searchQuery.trim().toLowerCase();
    const listAps = diffKeys.map(k => apByIata[k]).filter(Boolean).filter(a => {
      if (!q) return true;
      return (a.name + a.iata + a.prov).toLowerCase().includes(q);
    });
    elLeftCount.textContent = listAps.length;

    elLeftList.innerHTML = listAps.map(a => {
      const df = DATA.diff_28[a.iata];
      return `
        <div class="roster-item ${a.iata === iata ? "active" : ""}" data-diff-iata="${a.iata}">
          <div class="ri-left">
            <div class="ri-name">${a.name} (${a.iata})</div>
            <div class="ri-sub">存${df.retained.length} · <span style="color:#fb7185">亡${df.lost.length}</span> · <span style="color:#34d399">新${df.new.length}</span></div>
          </div>
          <span class="ri-badge c-${a.cat}">${a.cat}</span>
        </div>
      `;
    }).join("");

    // Right panel
    elRightHead.innerHTML = `
      <div class="rh-top">
        <span class="ri-badge c-${ap.cat}">2019-12 vs 2026-12 实测生灭</span>
        <span class="rh-code">${ap.iata}</span>
      </div>
      <div class="rh-title" style="margin-top:5px">${ap.name}</div>
      <div class="rh-kpi-grid">
        <div class="kpi-box"><div class="kpi-val" style="color:#60a5fa">${diff.retained.length}</div><div class="kpi-lbl">稳健留存航点</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#fb7185">-${diff.lost.length}</div><div class="kpi-lbl">2026已消失航点</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#34d399">+${diff.new.length}</div><div class="kpi-lbl">2026新增航点</div></div>
      </div>
    `;

    const pillBar = `
      <div class="diff-pill-bar">
        <button class="diff-pill ${state.diffFilter === "all" ? "active" : ""}" data-df="all">全部显示</button>
        <button class="diff-pill ${state.diffFilter === "lost" ? "active" : ""}" data-df="lost" style="color:#fda4af">仅看消失(${diff.lost.length})</button>
        <button class="diff-pill ${state.diffFilter === "new" ? "active" : ""}" data-df="new" style="color:#6ee7b7">仅看新增(${diff.new.length})</button>
        <button class="diff-pill ${state.diffFilter === "retained" ? "active" : ""}" data-df="retained" style="color:#93c5fd">仅看留存(${diff.retained.length})</button>
      </div>
    `;

    function buildDiffList(arr, title, color) {
      if (!arr.length) return "";
      let h = `<div class="group-title" style="color:${color}"><span>${title}</span><span>${arr.length} 城</span></div>`;
      arr.forEach(r => {
        h += `
          <div class="city-row" data-lon="${r.coord[0]}" data-lat="${r.coord[1]}">
            <div class="cr-top"><span class="cr-city">${r.country} · ${r.city}</span><span class="cr-dist">${r.dist_km.toLocaleString()} km</span></div>
            <div class="cr-geo">${r.geo}</div>
            ${r.al_2019.length ? `<div class="cr-airlines"><strong>2019航司：</strong>${r.al_2019.join("、")}</div>` : ""}
            ${r.al_2026.length ? `<div class="cr-freq"><strong>2026航司：</strong>${r.al_2026.join("、")}</div>` : `<div class="cr-freq" style="color:#fb7185">2026已彻底停飞</div>`}
          </div>
        `;
      });
      return h;
    }

    let bodyHtml = pillBar;
    if (state.diffFilter === "all" || state.diffFilter === "lost") bodyHtml += buildDiffList(diff.lost, "✕ 2019有 → 2026已消失航点", "#fb7185");
    if (state.diffFilter === "all" || state.diffFilter === "new") bodyHtml += buildDiffList(diff.new, "✦ 2026新增爆发航点", "#34d399");
    if (state.diffFilter === "all" || state.diffFilter === "retained") bodyHtml += buildDiffList(diff.retained, "● 2019–2026稳健留存航点", "#60a5fa");
    elRightBody.innerHTML = bodyHtml;

    elLegend.innerHTML = `
      <span class="leg-item"><span class="leg-line" style="background:#f43f5e;border-top:2px dashed #f43f5e"></span>红色虚线：2019有 → 2026已消失</span>
      <span class="leg-item"><span class="leg-line" style="background:#10b981"></span>翠绿动效：2026新增爆发航线</span>
      <span class="leg-item"><span class="leg-line" style="background:#3b82f6"></span>湛蓝实线：2019–2026稳健留存</span>
    `;

    const buildLineArr = (arr, status, color, dashed) => arr.map(r => ({
      kind: "diffRoute",
      status,
      fromName: ap.name,
      city: r.city,
      country: r.country,
      cont: r.cont,
      geo: r.geo,
      dist_km: r.dist_km,
      al_2019: r.al_2019,
      al_2026: r.al_2026,
      coords: [ap.coord, r.coord],
      lineStyle: { color, width: status === "new" ? 2.1 : 1.35, opacity: status === "retained" ? 0.42 : 0.82, curveness: 0.22, type: dashed ? "dashed" : "solid" },
    }));

    const showLost = state.diffFilter === "all" || state.diffFilter === "lost";
    const showNew = state.diffFilter === "all" || state.diffFilter === "new";
    const showRet = state.diffFilter === "all" || state.diffFilter === "retained";

    const linesLost = showLost ? buildLineArr(diff.lost, "lost", "#f43f5e", true) : [];
    const linesNew = showNew ? buildLineArr(diff.new, "new", "#10b981", false) : [];
    const linesRet = showRet ? buildLineArr(diff.retained, "retained", "#3b82f6", false) : [];

    const allPts = [];
    if (showLost) diff.lost.forEach(r => allPts.push({ kind: "overseasCity", name: r.city, city: r.city, country: r.country, cont: r.cont, geo: r.geo, dist_km: r.dist_km, value: [r.coord[0], r.coord[1], 1], itemStyle: { color: "#f43f5e" } }));
    if (showNew) diff.new.forEach(r => allPts.push({ kind: "overseasCity", name: r.city, city: r.city, country: r.country, cont: r.cont, geo: r.geo, dist_km: r.dist_km, value: [r.coord[0], r.coord[1], 2], itemStyle: { color: "#10b981" } }));
    if (showRet) diff.retained.forEach(r => allPts.push({ kind: "overseasCity", name: r.city, city: r.city, country: r.country, cont: r.cont, geo: r.geo, dist_km: r.dist_km, value: [r.coord[0], r.coord[1], 3], itemStyle: { color: "#3b82f6" } }));

    const center = keepView ? state.viewCenter : [72, 29];
    const zoom = keepView ? state.viewZoom : 1.48;
    const opt = geoBaseOption("world", center, zoom);
    opt.series = [
      { name: "稳健留存", type: "lines", coordinateSystem: "geo", zlevel: 1, tooltip: { formatter: formatLineTooltip }, data: linesRet },
      { name: "已消失航线", type: "lines", coordinateSystem: "geo", zlevel: 2, tooltip: { formatter: formatLineTooltip }, data: linesLost },
      {
        name: "2026新增航线",
        type: "lines",
        coordinateSystem: "geo",
        zlevel: 3,
        effect: { show: state.animOn && linesNew.length > 0, period: 4.5, trailLength: 0.28, symbol: PLANE_PATH, symbolSize: 11, color: "#6ee7b7" },
        tooltip: { formatter: formatLineTooltip },
        data: linesNew,
      },
      { name: "境外城市", type: "scatter", coordinateSystem: "geo", zlevel: 4, symbolSize: 7, tooltip: { formatter: formatPointTooltip }, data: allPts },
      {
        name: "选中机场",
        type: "effectScatter",
        coordinateSystem: "geo",
        zlevel: 5,
        rippleEffect: { brushType: "stroke", scale: 4.5 },
        symbolSize: 13,
        itemStyle: { color: "#38bdf8" },
        label: { show: true, position: "top", formatter: `${ap.name} (${ap.iata})`, color: "#fff", fontWeight: "bold", backgroundColor: "rgba(15,23,42,0.88)", padding: [3, 7], borderRadius: 5, borderColor: "#38bdf8", borderWidth: 1 },
        data: [{ kind: "cnAirport", name: ap.name, iata: ap.iata, value: [ap.coord[0], ap.coord[1], 1] }],
      },
    ];
    chart.setOption(opt, true);
  }

  // =========================================================================
  // MODE 3: 84 COUNTRIES / 208 CITIES REVERSE PERSPECTIVE
  // =========================================================================
  function renderModeCountry(keepView) {
    elLeftTitle.textContent = "全球 84 个通航国家/地区";
    elLeftSearch.placeholder = "搜索国家或冷门城市，如 匈牙利、美娜多、海参崴...";
    elLeftFilters.innerHTML = `<span class="chip active">点选任意国家，反查全中国哪些机场直飞它！</span>`;

    const q = state.searchQuery.trim().toLowerCase();
    const matchedCountries = DATA.countries.filter(c => {
      if (!q) return true;
      return c.country.toLowerCase().includes(q) || c.cont.toLowerCase().includes(q) || c.cities.some(ct => ct.toLowerCase().includes(q));
    });
    elLeftCount.textContent = matchedCountries.length;

    const cObj = DATA.countries.find(c => c.country === state.selectedCountry) || matchedCountries[0] || DATA.countries[0];
    state.selectedCountry = cObj.country;

    elLeftList.innerHTML = matchedCountries.map(c => `
      <div class="roster-item ${c.country === cObj.country ? "active" : ""}" data-country="${c.country}">
        <div class="ri-left">
          <div class="ri-name">${c.country} <span style="color:#94a3b8;font-weight:400;font-size:0.72rem">(${c.cont})</span></div>
          <div class="ri-sub">通航 ${c.cities.length} 城 · 中国 ${c.cn_airports.length} 座机场直飞</div>
        </div>
        <span class="ri-badge c-1A">${c.cn_airports.length}场</span>
      </div>
    `).join("");

    // Collect all cities in this country + all Chinese airports flying into them
    const targetCities = cObj.cities.map(cname => cityByName[cname]).filter(Boolean);
    const lines = [];
    const cnSet = new Map();
    targetCities.forEach(ct => {
      ct.cn_airports.forEach(src => {
        const cnAp = apByIata[src.iata];
        if (!cnAp) return;
        cnSet.set(cnAp.iata, cnAp);
        lines.push({
          kind: "route2026",
          fromName: cnAp.name,
          fromIata: cnAp.iata,
          city: ct.city,
          country: ct.country,
          cont: ct.cont,
          geo: ct.geo,
          airlines: src.airlines,
          freq: src.cargo ? "国际全货机常态运营" : "2026定期客运/口岸航线",
          dist_km: Math.round(Math.hypot((cnAp.coord[0] - ct.coord[0]) * 95, (cnAp.coord[1] - ct.coord[1]) * 111)),
          coords: [cnAp.coord, ct.coord],
          lineStyle: { color: src.cargo ? "#a855f7" : "#10b981", width: 1.55, opacity: 0.65, curveness: 0.22, type: src.cargo ? "dashed" : "solid" },
        });
      });
    });

    elRightHead.innerHTML = `
      <div class="rh-top"><span class="ri-badge c-2A">${cObj.cont}</span><span class="rh-code">反向透视</span></div>
      <div class="rh-title" style="margin-top:5px">${cObj.country}</div>
      <div class="rh-kpi-grid">
        <div class="kpi-box"><div class="kpi-val">${targetCities.length}</div><div class="kpi-lbl">通航目的城市</div></div>
        <div class="kpi-box"><div class="kpi-val">${cnSet.size}</div><div class="kpi-lbl">中国直飞机场数</div></div>
        <div class="kpi-box"><div class="kpi-val">${lines.length}</div><div class="kpi-lbl">直飞城际航线对</div></div>
      </div>
    `;

    elRightBody.innerHTML = targetCities.map(ct => `
      <div class="city-row" data-lon="${ct.coord[0]}" data-lat="${ct.coord[1]}">
        <div class="cr-top"><span class="cr-city">${ct.city}</span><span class="cr-dist">${ct.cn_airports.length} 座中国机场直飞</span></div>
        <div class="cr-geo">${ct.geo}</div>
        <div class="cr-airlines"><strong>中国直飞机场：</strong>${ct.cn_airports.map(x => `${x.name}(${x.iata})`).join("、")}</div>
      </div>
    `).join("");

    elLegend.innerHTML = `
      <span class="leg-item"><span class="leg-dot" style="background:#38bdf8"></span>中国出发机场 (${cnSet.size}座)</span>
      <span class="leg-item"><span class="leg-dot" style="background:#10b981"></span>${cObj.country}通航城市 (${targetCities.length}城)</span>
      <span class="leg-item"><span class="leg-line" style="background:#a855f7"></span>紫色虚线：纯全货机直飞</span>
    `;

    // Center midpoint between China and target country
    const avgLon = targetCities.reduce((s, c) => s + c.coord[0], 0) / Math.max(1, targetCities.length);
    const avgLat = targetCities.reduce((s, c) => s + c.coord[1], 0) / Math.max(1, targetCities.length);
    const midLon = (108 + avgLon) / 2;
    const midLat = (32 + avgLat) / 2;
    const spread = Math.hypot(108 - avgLon, 32 - avgLat);
    const zoom = keepView ? state.viewZoom : (spread > 90 ? 1.3 : (spread > 45 ? 1.8 : 2.9));
    const center = keepView ? state.viewCenter : [midLon, midLat];

    const opt = geoBaseOption("world", center, zoom);
    opt.series = [
      {
        name: "反向汇聚航线",
        type: "lines",
        coordinateSystem: "geo",
        zlevel: 2,
        effect: { show: state.animOn && lines.length > 0, period: 4.8, trailLength: 0.25, symbol: PLANE_PATH, symbolSize: 10, color: "#6ee7b7" },
        tooltip: { formatter: formatLineTooltip },
        data: lines,
      },
      {
        name: "中国出发机场",
        type: "scatter",
        coordinateSystem: "geo",
        zlevel: 3,
        symbolSize: 8,
        itemStyle: { color: "#38bdf8" },
        label: { show: cnSet.size <= 16, position: "left", formatter: "{b}", color: "#cbd5e1", fontSize: 10 },
        tooltip: { formatter: formatPointTooltip },
        data: Array.from(cnSet.values()).map(a => ({ kind: "cnAirport", name: a.name, iata: a.iata, value: [a.coord[0], a.coord[1], 1] })),
      },
      {
        name: "目的国城市",
        type: "effectScatter",
        coordinateSystem: "geo",
        zlevel: 4,
        rippleEffect: { brushType: "stroke", scale: 3.8 },
        symbolSize: 11,
        itemStyle: { color: "#10b981", shadowBlur: 14, shadowColor: "#10b981" },
        label: { show: true, position: "right", formatter: "{b}", color: "#fff", fontWeight: "bold", fontSize: 11, backgroundColor: "rgba(4,9,20,0.78)", padding: [2, 6], borderRadius: 4 },
        tooltip: { formatter: formatPointTooltip },
        data: targetCities.map(c => ({ kind: "overseasCity", name: c.city, city: c.city, country: c.country, cont: c.cont, geo: c.geo, value: [c.coord[0], c.coord[1], 1] })),
      },
    ];
    chart.setOption(opt, true);
  }

  // =========================================================================
  // MODE 4: DOMESTIC HSR 3.5H KILL-ZONE VS FRONTIER BOOM (CHINA MAP)
  // =========================================================================
  function renderModeDomestic() {
    elLeftTitle.textContent = "国内空间重构经典走廊";
    elLeftSearch.placeholder = "筛选国内走廊...";
    elLeftFilters.innerHTML = `<span class="chip active">3.5小时高铁生死线 (~1,200km) vs 边疆长途爆发</span>`;
    const q = state.searchQuery.trim().toLowerCase();
    const visCorridors = DATA.domestic_corridors.filter(c => !q || (c.from_name + c.to_name + c.note + c.from + c.to).toLowerCase().includes(q));
    elLeftCount.textContent = visCorridors.length;

    const typeColors = { boom: "#10b981", trunk: "#f59e0b", hsr_kill: "#f43f5e" };
    const typeLabels = { boom: "边疆长途爆发", trunk: "超级宽体干线", hsr_kill: "高铁3.5h绞杀" };

    elLeftList.innerHTML = visCorridors.map((c, i) => `
      <div class="roster-item" data-dom-lon="${(c.from_coord[0]+c.to_coord[0])/2}" data-dom-lat="${(c.from_coord[1]+c.to_coord[1])/2}">
        <div class="ri-left">
          <div class="ri-name">${c.from_name} ⇄ ${c.to_name}</div>
          <div class="ri-sub">${c.dist} km · ${typeLabels[c.type]}</div>
        </div>
        <span class="ri-badge" style="background:${typeColors[c.type]}33;color:${typeColors[c.type]};border:1px solid ${typeColors[c.type]}88">${c.dist}km</span>
      </div>
    `).join("");

    elRightHead.innerHTML = `
      <div class="rh-top"><span class="ri-badge c-1E">国内航距生死规律</span></div>
      <div class="rh-title" style="margin-top:5px">3.5 小时高铁绞杀圈与边疆蓝海</div>
      <div class="rh-kpi-grid">
        <div class="kpi-box"><div class="kpi-val" style="color:#fb7185">≤1,200km</div><div class="kpi-lbl">高铁必胜绞杀区</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#34d399">≥2,000km</div><div class="kpi-lbl">民航绝对爆发区</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#fcd34d">~88%</div><div class="kpi-lbl">737/320窄体占比</div></div>
      </div>
    `;

    elRightBody.innerHTML = `
      <div class="info-card rose"><strong>为什么中东部短途越来越难飞？</strong>350km/h 高铁成网后，3.5 小时（约 1,200km）以内点对点时效完胜民航。沪宁、京济、武长、合沪、京太、广桂等中短途被彻底抽干，连带把合肥、南昌、太原、石家庄的国际客流也吸进了上海浦东与北京大兴。</div>
      <div class="info-card emerald"><strong>为什么新疆喀什(+159%)、阿勒泰(+322%)暴涨？</strong>北上广深直接派出 A321neo / B737 MAX 越过乌鲁木齐直飞 3,500–4,100km 外的南疆与北疆，彻底无高铁替代，成为 2026 国内最赚钱的增量蓝海。</div>
      ${DATA.domestic_corridors.map(c => `
        <div class="city-row">
          <div class="cr-top"><span class="cr-city" style="color:${typeColors[c.type]}">${c.from_name} ⇄ ${c.to_name}</span><span class="cr-dist">${c.dist} km</span></div>
          <div class="cr-geo">${c.note}</div>
        </div>
      `).join("")}
    `;

    elLegend.innerHTML = `
      <span class="leg-item"><span class="leg-line" style="background:#10b981"></span>翠绿动效：2,500–4,100km 边疆长途爆发</span>
      <span class="leg-item"><span class="leg-line" style="background:#f59e0b"></span>金色实线：黄金宽体干线 (京沪/京广)</span>
      <span class="leg-item"><span class="leg-line" style="background:#f43f5e"></span>猩红虚线：≤1,200km 高铁绞杀/抽血走廊</span>
    `;

    const linesBoom = DATA.domestic_corridors.filter(c => c.type !== "hsr_kill").map(c => ({
      kind: "domestic", ...c,
      coords: [c.from_coord, c.to_coord],
      lineStyle: { color: typeColors[c.type], width: 2.5, opacity: 0.85, curveness: 0.2 },
    }));
    const linesKill = DATA.domestic_corridors.filter(c => c.type === "hsr_kill").map(c => ({
      kind: "domestic", ...c,
      coords: [c.from_coord, c.to_coord],
      lineStyle: { color: "#f43f5e", width: 2.2, opacity: 0.85, curveness: 0.2, type: "dashed" },
    }));

    const ptsMap = new Map();
    DATA.domestic_corridors.forEach(c => {
      ptsMap.set(c.from, { name: c.from_name, value: [c.from_coord[0], c.from_coord[1], 1] });
      ptsMap.set(c.to, { name: c.to_name, value: [c.to_coord[0], c.to_coord[1], 1] });
    });

    const opt = geoBaseOption("china", [104, 36], 1.25);
    opt.series = [
      {
        name: "边疆爆发与干线",
        type: "lines",
        coordinateSystem: "geo",
        zlevel: 2,
        effect: { show: state.animOn, period: 4.0, trailLength: 0.25, symbol: PLANE_PATH, symbolSize: 12, color: "#fff" },
        tooltip: { formatter: formatLineTooltip },
        data: linesBoom,
      },
      {
        name: "高铁绞杀区",
        type: "lines",
        coordinateSystem: "geo",
        zlevel: 2,
        tooltip: { formatter: formatLineTooltip },
        data: linesKill,
      },
      {
        name: "节点机场",
        type: "effectScatter",
        coordinateSystem: "geo",
        zlevel: 4,
        symbolSize: 9,
        itemStyle: { color: "#38bdf8" },
        label: { show: true, position: "right", formatter: "{b}", color: "#f8fafc", fontSize: 11, fontWeight: "bold", backgroundColor: "rgba(4,9,20,0.7)", padding: [2, 5], borderRadius: 4 },
        data: Array.from(ptsMap.values()),
      },
    ];
    chart.setOption(opt, true);
  }

  // =========================================================================
  // MODE 5: DUAL-AIRPORT SIDE-BY-SIDE PK COMPARISON
  // =========================================================================
  function renderModePK(keepView) {
    const apA = apByIata[state.pkA] || DATA.airports[0];
    const apB = apByIata[state.pkB] || DATA.airports[1];

    elLeftTitle.textContent = "双机场同屏 PK 对比";
    elLeftSearch.placeholder = "使用下方快捷对决或自由选择任意两座机场";
    elLeftFilters.innerHTML = `<span class="chip active">对比两座机场的独有航点与网络重合度</span>`;
    elLeftCount.textContent = "PK";

    const optsHtml = DATA.airports.map(a => `<option value="${a.iata}">${a.name} (${a.iata}) · 外国${a.f_cnt}</option>`).join("");
    const presets = [
      ["PVG", "CAN", "上海浦东 vs 广州白云（中国国际双王对决）"],
      ["PEK", "PKX", "北京首都 vs 北京大兴（北京双场格局）"],
      ["TFU", "CKG", "成都天府 vs 重庆江北（成渝双核门户）"],
      ["SZX", "CAN", "深圳宝安 vs 广州白云（大湾区双雄）"],
      ["HGH", "NKG", "杭州萧山 vs 南京禄口（长三角副中心）"],
      ["XMN", "TAO", "厦门高崎 vs 青岛胶东（南北沿海强港）"],
      ["DLU", "HSN", "大理凤仪(无名) vs 舟山普陀山(挂牌空壳)"],
    ];

    elLeftList.innerHTML = `
      <div class="pk-select-box">
        <div>
          <label style="color:#38bdf8">● 蓝方机场 A</label>
          <select id="sel-pk-a">${optsHtml}</select>
        </div>
        <div>
          <label style="color:#f59e0b">● 橙方机场 B</label>
          <select id="sel-pk-b">${optsHtml}</select>
        </div>
        <div style="font-size:0.75rem;font-weight:800;color:#94a3b8;margin-top:6px">热门经典对决一键切换：</div>
        <div>
          ${presets.map(([a, b, lbl]) => `<button class="pk-preset-btn" data-pka="${a}" data-pkb="${b}">${lbl}</button>`).join("")}
        </div>
      </div>
    `;
    document.getElementById("sel-pk-a").value = apA.iata;
    document.getElementById("sel-pk-b").value = apB.iata;
    document.getElementById("sel-pk-a").addEventListener("change", e => { state.pkA = e.target.value; renderModePK(false); });
    document.getElementById("sel-pk-b").addEventListener("change", e => { state.pkB = e.target.value; renderModePK(false); });
    elLeftList.querySelectorAll(".pk-preset-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        state.pkA = btn.dataset.pka;
        state.pkB = btn.dataset.pkb;
        renderModePK(false);
      });
    });

    const mapA = new Map(apA.routes.map(r => [r.city, r]));
    const mapB = new Map(apB.routes.map(r => [r.city, r]));
    const onlyA = [], onlyB = [], shared = [];
    mapA.forEach((r, city) => {
      if (mapB.has(city)) shared.push(r);
      else onlyA.push(r);
    });
    mapB.forEach((r, city) => {
      if (!mapA.has(city)) onlyB.push(r);
    });
    const unionCnt = onlyA.length + onlyB.length + shared.length;
    const jaccard = unionCnt > 0 ? Math.round((shared.length / unionCnt) * 100) : 0;

    elRightHead.innerHTML = `
      <div class="rh-top"><span class="ri-badge c-1A">双场同屏网络 PK</span><span class="rh-code">重合度 ${jaccard}%</span></div>
      <div class="rh-title" style="margin-top:5px"><span style="color:#38bdf8">${apA.name}</span> vs <span style="color:#f59e0b">${apB.name}</span></div>
      <div class="rh-kpi-grid">
        <div class="kpi-box"><div class="kpi-val" style="color:#38bdf8">${onlyA.length}</div><div class="kpi-lbl">${apA.iata} 独有航点</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#34d399">${shared.length}</div><div class="kpi-lbl">两场共同重叠</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#fbbf24">${onlyB.length}</div><div class="kpi-lbl">${apB.iata} 独有航点</div></div>
      </div>
    `;

    const renderMini = (arr, title, col) => {
      if (!arr.length) return "";
      return `<div class="group-title" style="color:${col}"><span>${title}</span><span>${arr.length} 城</span></div>` +
        arr.map(r => `
          <div class="city-row" data-lon="${r.coord[0]}" data-lat="${r.coord[1]}">
            <div class="cr-top"><span class="cr-city">${r.country} · ${r.city}</span><span class="cr-dist">${r.cont}</span></div>
            <div class="cr-geo">${r.geo}</div>
          </div>
        `).join("");
    };

    elRightBody.innerHTML =
      renderMini(onlyA, `● ${apA.name} (${apA.iata}) 独有优势航点`, "#38bdf8") +
      renderMini(onlyB, `● ${apB.name} (${apB.iata}) 独有优势航点`, "#fbbf24") +
      renderMini(shared, `● 两座机场共同通航重叠点`, "#34d399");

    elLegend.innerHTML = `
      <span class="leg-item"><span class="leg-line" style="background:#38bdf8"></span>蓝线：${apA.name} 独有 (${onlyA.length})</span>
      <span class="leg-item"><span class="leg-line" style="background:#f59e0b"></span>橙线：${apB.name} 独有 (${onlyB.length})</span>
      <span class="leg-item"><span class="leg-line" style="background:#10b981"></span>绿线：两场共同重叠 (${shared.length})</span>
    `;

    const mkLine = (srcAp, r, color, opacity, width) => ({
      kind: "route2026",
      fromName: srcAp.name,
      fromIata: srcAp.iata,
      city: r.city,
      country: r.country,
      cont: r.cont,
      geo: r.geo,
      airlines: r.airlines,
      freq: r.freq,
      dist_km: r.dist_km,
      coords: [srcAp.coord, r.coord],
      lineStyle: { color, width, opacity, curveness: 0.22 },
    });

    const linesA = onlyA.map(r => mkLine(apA, r, "#38bdf8", 0.78, 1.55));
    const linesB = onlyB.map(r => mkLine(apB, r, "#f59e0b", 0.78, 1.55));
    const linesSh = shared.map(r => mkLine(apA, r, "#10b981", 0.35, 1.0));

    const pts = [
      ...onlyA.map(r => ({ kind: "overseasCity", name: r.city, city: r.city, country: r.country, cont: r.cont, geo: r.geo, value: [r.coord[0], r.coord[1], 1], itemStyle: { color: "#38bdf8" } })),
      ...onlyB.map(r => ({ kind: "overseasCity", name: r.city, city: r.city, country: r.country, cont: r.cont, geo: r.geo, value: [r.coord[0], r.coord[1], 1], itemStyle: { color: "#f59e0b" } })),
      ...shared.map(r => ({ kind: "overseasCity", name: r.city, city: r.city, country: r.country, cont: r.cont, geo: r.geo, value: [r.coord[0], r.coord[1], 1], itemStyle: { color: "#10b981" } })),
    ];

    const center = keepView ? state.viewCenter : [68, 26];
    const zoom = keepView ? state.viewZoom : 1.38;
    const opt = geoBaseOption("world", center, zoom);
    opt.series = [
      { name: "重叠航线", type: "lines", coordinateSystem: "geo", zlevel: 1, tooltip: { formatter: formatLineTooltip }, data: linesSh },
      { name: "机场A独有", type: "lines", coordinateSystem: "geo", zlevel: 2, effect: { show: state.animOn && linesA.length > 0, period: 5.2, trailLength: 0.24, symbol: PLANE_PATH, symbolSize: 10, color: "#7dd3fc" }, tooltip: { formatter: formatLineTooltip }, data: linesA },
      { name: "机场B独有", type: "lines", coordinateSystem: "geo", zlevel: 3, effect: { show: state.animOn && linesB.length > 0, period: 5.5, trailLength: 0.24, symbol: PLANE_PATH, symbolSize: 10, color: "#fde68a" }, tooltip: { formatter: formatLineTooltip }, data: linesB },
      { name: "境外点", type: "scatter", coordinateSystem: "geo", zlevel: 4, symbolSize: 6.5, tooltip: { formatter: formatPointTooltip }, data: pts },
      {
        name: "PK双方机场",
        type: "effectScatter",
        coordinateSystem: "geo",
        zlevel: 5,
        rippleEffect: { brushType: "stroke", scale: 4.0 },
        symbolSize: 13,
        label: { show: true, position: "top", formatter: "{b}", color: "#fff", fontWeight: "bold", fontSize: 11, backgroundColor: "rgba(15,23,42,0.88)", padding: [2, 6], borderRadius: 4 },
        data: [
          { kind: "cnAirport", name: `A: ${apA.name}`, iata: apA.iata, value: [apA.coord[0], apA.coord[1], 1], itemStyle: { color: "#38bdf8" } },
          { kind: "cnAirport", name: `B: ${apB.name}`, iata: apB.iata, value: [apB.coord[0], apB.coord[1], 1], itemStyle: { color: "#f59e0b" } },
        ],
      },
    ];
    chart.setOption(opt, true);
  }

  // =========================================================================
  // MODE 6: GLOBAL HUBS BENCHMARK & CHINA-EUROPE RUSSIAN AIRSPACE DETOUR
  // =========================================================================
  function renderModeGlobalEU() {
    const hubs = DATA.global_hubs || [];
    const ctryBench = DATA.global_countries || [];
    const ce = DATA.cn_eu_corridor || { routes: [] };

    elLeftTitle.textContent = "全球 24 大超级枢纽对标";
    elLeftSearch.placeholder = "点击下方枢纽对比中国 vs 欧洲/中东/亚太...";
    elLeftFilters.innerHTML = `<span class="chip active">同源全球4,038机场库 (Jonty/airline-route-data)</span>`;
    elLeftCount.textContent = hubs.length;

    elLeftList.innerHTML = hubs.map((h, i) => {
      const isCN = h.region === "中国内地";
      const badgeCol = isCN ? "c-1A" : (h.region.includes("欧洲") ? "c-1C" : "c-2A");
      return `
        <div class="roster-item" data-hub-lon="${h.coord[0]}" data-hub-lat="${h.coord[1]}">
          <div class="ri-left">
            <div class="ri-name">${i + 1}. ${h.name_cn} (${h.iata})</div>
            <div class="ri-sub">国际${h.intl_dests}城(${h.intl_share_pct}%) · 国内${h.domestic_dests} · ${h.intl_countries}国</div>
          </div>
          <span class="ri-badge ${badgeCol}">${h.region.slice(0, 2)}</span>
        </div>
      `;
    }).join("");

    elRightHead.innerHTML = `
      <div class="rh-top"><span class="ri-badge c-1E">全球4,038机场实证</span><span class="rh-code">中欧直飞垄断</span></div>
      <div class="rh-title" style="margin-top:5px">中欧俄领空绕飞墙 & 全球枢纽横评</div>
      <div class="rh-kpi-grid">
        <div class="kpi-box"><div class="kpi-val" style="color:#38bdf8">${ce.cn_only_pairs || 102}/${ce.total_city_pairs || 115}</div><div class="kpi-lbl">中方独家直飞中欧</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#34d399">${ce.cn_carrier_share_pct || 90.1}%</div><div class="kpi-lbl">中方承运航线对份额</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#fb7185">+2~4h</div><div class="kpi-lbl">欧方南绕增耗航时</div></div>
      </div>
    `;

    const ctryRowsHtml = ctryBench.map(c => `
      <div class="city-row">
        <div class="cr-top">
          <span class="cr-city">${c.country_cn}（共${c.total_airports_in_db}场 · 国际${c.intl_active_airports}场）</span>
          <span class="cr-dist">${c.intl_airport_ratio_pct}%有国际</span>
        </div>
        <div class="cr-geo">场均国际航点：<strong>${c.avg_intl_dests_per_intl_ap}</strong> ｜ Top3集中度：${c.top3_intl_share_pct}%（${c.top3_hubs.join("、")}）</div>
      </div>
    `).join("");

    elRightBody.innerHTML = `
      <div class="info-card">
        <strong>① 为什么浦东吞吐量吊打法兰克福，国际航点却只有其 1/3？</strong><br/>
        法兰克福(275国际, 96.5%)、阿姆斯特丹(269国际, 100%)、巴黎(269国际)的平均国际航程仅 <strong>4.8–5.1 小时</strong>——欧洲小国林立，飞 1.5 小时就算国际线！而中国(国际占比27.2%)与美国(仅12.7%)是大陆型巨无霸，浦东 144 个国内航点对应着欧洲申根区内的“国际航线”，浦东国际平均航程高达 <strong>8.2 小时</strong>（与纽约 JFK 8.1h 同档）！
      </div>
      <div class="info-card rose">
        <strong>② 俄领空成本墙造就中方 90.1% 中欧垄断：</strong><br/>
        在 4,038 座全球机场实时库中，中国内地 ↔ 欧洲32国共 <strong>115 条直飞航线</strong>：<strong>中方独家 102 条(88.7%)</strong>、中欧共飞仅 10 条、欧方独家仅 3 条！图中<span style="color:#38bdf8">蓝线</span>为中方直穿西伯利亚领空（如京沪→伦敦/法兰克福约 9.5–11h），<span style="color:#fb7185">红折线</span>为欧洲航司被迫南绕土耳其—高加索—中亚（增耗 2–4 小时与巨额航油）。
      </div>
      <div class="group-title"><span>中欧美日韩 10 国机场国际化结构横评</span><span>10 国</span></div>
      ${ctryRowsHtml}
    `;

    elLegend.innerHTML = `
      <span class="leg-item"><span class="leg-line" style="background:#38bdf8"></span>蓝线：中方直穿俄领空独家直飞 (${ce.cn_only_pairs || 102}条)</span>
      <span class="leg-item"><span class="leg-line" style="background:#f59e0b"></span>金线：中欧共同执飞 (${ce.both_fly_pairs || 10}条)</span>
      <span class="leg-item"><span class="leg-line" style="background:#f43f5e"></span>红折线：欧方南绕土耳其-高加索-中亚航路演示 (+2~4h)</span>
    `;

    // Real China-Europe direct routes (Chinese carriers over Siberia)
    const cnOnlyLines = (ce.routes || []).filter(r => r.dominance === "cn_only").map(r => ({
      kind: "route2026",
      fromName: r.from_city,
      fromIata: r.from_iata,
      city: r.to_city,
      country: r.to_country,
      cont: "欧洲(中方直穿俄领空)",
      geo: `实际排班飞行约 ${r.min} 分钟（直穿西伯利亚领空捷径）`,
      airlines: r.cn_carriers,
      freq: "中方航司独家直飞（无欧方竞品）",
      dist_km: r.km,
      coords: [r.from_coord, r.to_coord],
      lineStyle: { color: "#38bdf8", width: 1.25, opacity: 0.52, curveness: -0.24 },
    }));

    const bothLines = (ce.routes || []).filter(r => r.dominance !== "cn_only").map(r => ({
      kind: "route2026",
      fromName: r.from_city,
      fromIata: r.from_iata,
      city: r.to_city,
      country: r.to_country,
      cont: "欧洲(中欧博弈航线)",
      geo: `排班飞行约 ${r.min} 分钟`,
      airlines: [...r.cn_carriers, ...r.eu_carriers],
      freq: r.dominance === "both" ? "中欧双方共飞（欧方需绕飞南线）" : "欧方独家执飞",
      dist_km: r.km,
      coords: [r.from_coord, r.to_coord],
      lineStyle: { color: "#f59e0b", width: 2.0, opacity: 0.85, curveness: -0.24 },
    }));

    // Explicit multi-point southern detour trajectories illustrating European carriers avoiding Russian airspace!
    const detourPolylines = [
      {
        name: "欧方南绕演示：伦敦(LHR)→土耳其→高加索→中亚→上海(PVG)",
        coords: [[-0.45, 51.47], [16.5, 46.5], [29.0, 41.2], [44.8, 41.7], [55.0, 41.5], [77.0, 42.5], [100.0, 38.0], [121.8, 31.14]],
        lineStyle: { color: "#f43f5e", width: 2.6, opacity: 0.92, type: "dashed" },
      },
      {
        name: "欧方南绕演示：法兰克福(FRA)→黑海以南→巴库→新疆→北京(PEK)",
        coords: [[8.56, 50.03], [22.0, 44.0], [34.0, 40.5], [50.0, 40.4], [69.2, 41.2], [87.6, 43.8], [116.6, 40.07]],
        lineStyle: { color: "#fb7185", width: 2.4, opacity: 0.88, type: "dashed" },
      },
    ];

    const hubPts = hubs.map(h => ({
      name: `${h.name_cn} (${h.iata}) · 国际${h.intl_dests}城`,
      value: [h.coord[0], h.coord[1], h.intl_dests],
      symbolSize: Math.max(7, Math.min(16, h.intl_dests / 18)),
      itemStyle: { color: h.region === "中国内地" ? "#38bdf8" : (h.region.includes("欧洲") ? "#f59e0b" : "#10b981") },
    }));

    const opt = geoBaseOption("world", [65, 42], 1.85);
    opt.series = [
      {
        name: "中方独家直飞(直穿西伯利亚)",
        type: "lines",
        coordinateSystem: "geo",
        zlevel: 2,
        effect: { show: state.animOn, period: 5.0, trailLength: 0.22, symbol: PLANE_PATH, symbolSize: 9, color: "#bae6fd" },
        tooltip: { formatter: formatLineTooltip },
        data: cnOnlyLines,
      },
      {
        name: "中欧共飞",
        type: "lines",
        coordinateSystem: "geo",
        zlevel: 3,
        tooltip: { formatter: formatLineTooltip },
        data: bothLines,
      },
      {
        name: "欧方被迫南绕俄罗斯领空演示",
        type: "lines",
        polyline: true,
        coordinateSystem: "geo",
        zlevel: 4,
        effect: { show: state.animOn, period: 6.2, trailLength: 0.3, symbol: PLANE_PATH, symbolSize: 12, color: "#fda4af" },
        tooltip: { formatter: p => `<strong style="color:#fb7185">${p.data.name}</strong><br/>因俄罗斯领空互禁，欧洲航司被迫经土耳其/高加索/中亚南线大绕飞，单程多飞 2–4 小时！` },
        data: detourPolylines,
      },
      {
        name: "全球24大枢纽",
        type: "effectScatter",
        coordinateSystem: "geo",
        zlevel: 5,
        rippleEffect: { brushType: "stroke", scale: 3.0 },
        label: { show: true, position: "top", formatter: p => p.name.split(" ·")[0], color: "#f8fafc", fontSize: 10, backgroundColor: "rgba(4,9,20,0.72)", padding: [1, 4], borderRadius: 3 },
        data: hubPts,
      },
    ];
    chart.setOption(opt, true);

    // Click left hub to fly camera there
    elLeftList.querySelectorAll(".roster-item").forEach(el => {
      el.addEventListener("click", () => {
        const lon = parseFloat(el.dataset.hubLon);
        const lat = parseFloat(el.dataset.hubLat);
        if (!isNaN(lon)) chart.setOption({ geo: { center: [lon, lat], zoom: 3.5 } });
      });
    });
  }

  function renderCurrentMode(keepView) {
    if (state.mode === "radar86") renderModeRadar86(keepView);
    else if (state.mode === "diff28") renderModeDiff28(keepView);
    else if (state.mode === "pk") renderModePK(keepView);
    else if (state.mode === "country") renderModeCountry(keepView);
    else if (state.mode === "global_eu") renderModeGlobalEU();
    else if (state.mode === "domestic") renderModeDomestic();
  }

  // =========================================================================
  // EVENT BINDINGS
  // =========================================================================
  document.getElementById("mode-tabs").addEventListener("click", e => {
    const btn = e.target.closest(".mode-btn");
    if (!btn) return;
    document.querySelectorAll(".mode-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    state.mode = btn.dataset.mode;
    state.searchQuery = "";
    elLeftSearch.value = "";
    renderCurrentMode(false);
  });

  elLeftSearch.addEventListener("input", e => {
    state.searchQuery = e.target.value;
    renderCurrentMode(true);
  });

  elLeftFilters.addEventListener("click", e => {
    const chip = e.target.closest(".chip");
    if (!chip) return;
    if (chip.dataset.filter) { state.catFilter = chip.dataset.filter; renderCurrentMode(true); }
    else if (chip.dataset.grade) { state.gradeFilter = chip.dataset.grade; renderCurrentMode(true); }
  });

  elLeftList.addEventListener("click", e => {
    const item = e.target.closest(".roster-item");
    if (!item) return;
    if (item.dataset.iata) {
      state.selectedIata = item.dataset.iata;
      state.contFilter = "ALL";
      renderModeRadar86(false);
    } else if (item.dataset.diffIata) {
      state.selectedDiffIata = item.dataset.diffIata;
      renderModeDiff28(false);
    } else if (item.dataset.country) {
      state.selectedCountry = item.dataset.country;
      renderModeCountry(false);
    } else if (item.dataset.domLon) {
      chart.setOption({ geo: { center: [parseFloat(item.dataset.domLon), parseFloat(item.dataset.domLat)], zoom: 2.2 } });
    }
  });

  elRightBody.addEventListener("click", e => {
    const cp = e.target.closest(".cont-pill");
    if (cp) {
      state.contFilter = cp.dataset.cont;
      renderModeRadar86(true);
      return;
    }
    const dp = e.target.closest(".diff-pill");
    if (dp) {
      state.diffFilter = dp.dataset.df;
      renderModeDiff28(true);
      return;
    }
    const row = e.target.closest(".city-row");
    if (row && row.dataset.lon && row.dataset.lat) {
      const lon = parseFloat(row.dataset.lon);
      const lat = parseFloat(row.dataset.lat);
      chart.setOption({ geo: { center: [lon, lat], zoom: 4.5 } });
    }
  });

  // Map click -> select Chinese airport directly on the canvas!
  chart.on("click", params => {
    if (params.data && params.data.kind === "cnAirport" && params.data.iata) {
      if (state.mode === "radar86") {
        state.selectedIata = params.data.iata;
        state.contFilter = "ALL";
        renderModeRadar86(false);
      } else if (state.mode === "diff28" && DATA.diff_28[params.data.iata]) {
        state.selectedDiffIata = params.data.iata;
        renderModeDiff28(false);
      } else if (state.mode === "country") {
        // Jump straight to that Chinese airport in radar86 mode!
        state.mode = "radar86";
        state.selectedIata = params.data.iata;
        document.querySelectorAll(".mode-btn").forEach(b => b.classList.toggle("active", b.dataset.mode === "radar86"));
        renderModeRadar86(false);
      }
    }
  });

  // Top action buttons
  document.getElementById("btn-anim").addEventListener("click", function () {
    state.animOn = !state.animOn;
    this.classList.toggle("active", state.animOn);
    this.textContent = state.animOn ? "动效:开" : "动效:关";
    renderCurrentMode(true);
  });

  document.getElementById("btn-view-world").addEventListener("click", () => {
    if (state.mode === "domestic") { chart.setOption({ geo: { center: [104, 36], zoom: 1.2 } }); return; }
    chart.setOption({ geo: { center: [25, 22], zoom: 1.18 } });
  });
  document.getElementById("btn-view-asia").addEventListener("click", () => {
    if (state.mode === "domestic") { chart.setOption({ geo: { center: [104, 36], zoom: 1.25 } }); return; }
    chart.setOption({ geo: { center: [82, 30], zoom: 1.85 } });
  });
  document.getElementById("btn-view-china").addEventListener("click", () => {
    chart.setOption({ geo: { center: [106, 35], zoom: state.mode === "domestic" ? 1.35 : 3.4 } });
  });
  document.getElementById("btn-zen").addEventListener("click", function () {
    document.body.classList.toggle("zen-mode");
    this.classList.toggle("active", document.body.classList.contains("zen-mode"));
    this.textContent = document.body.classList.contains("zen-mode") ? "显示" : "全屏";
  });

  window.addEventListener("resize", () => chart.resize());

  document.getElementById("btn-lang-toggle").addEventListener("click", function () {
    LANG = isEn() ? "zh" : "en";
    localStorage.setItem("aviation_lang", LANG);
    syncChromeLang();
    renderCurrentMode(true);
  });

  // Initial launch (supports URL hash #global_eu, #pk, #diff28, #country, #domestic & ?lang=en|zh)
  syncChromeLang();
  const hashMode = (window.location.hash || "").replace("#", "");
  if (["radar86", "diff28", "pk", "country", "global_eu", "domestic"].includes(hashMode)) {
    state.mode = hashMode;
    document.querySelectorAll(".mode-btn").forEach(b => b.classList.toggle("active", b.dataset.mode === hashMode));
  }
  renderCurrentMode(false);
})();
