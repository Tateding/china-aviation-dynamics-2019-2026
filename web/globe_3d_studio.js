(function () {
  "use strict";

  const DATA = window.ROUTE_MAP_DATA;
  const WORLD = window.WORLD_GEOJSON;
  const I18N_EN = window.I18N_EN || {};
  if (!DATA || !WORLD || typeof Globe === "undefined") {
    alert("3D 地球引擎或数据未正确加载！");
    return;
  }

  const urlLang = new URLSearchParams(window.location.search).get("lang");
  let LANG = (urlLang === "en" || urlLang === "zh") ? urlLang : (localStorage.getItem("aviation_lang") || "en");
  const isEn = () => LANG === "en";
  const trAp = a => isEn() ? (I18N_EN.airports?.[a.iata] || a.name) : a.name;
  const trApShort = a => isEn() ? (I18N_EN.airports?.[a.iata] || a.name).replace(/ International Airport| Airport/g, "") : a.name.replace("国际机场", "").replace("机场", "");
  const trProv = p => isEn() ? (I18N_EN.provinces?.[p] || p) : p;
  const trCtry = c => isEn() ? (I18N_EN.countries?.[c] || c) : c;
  const trCity = c => isEn() ? (I18N_EN.cities?.[c] || c) : c;
  const trCont = c => isEn() ? (I18N_EN.continents?.[c] || c) : c;
  const trAl = al => isEn() ? (I18N_EN.airlines?.[al] || al) : al;
  const trCat = k => isEn() ? (I18N_EN.categories?.[k] || CAT_NAMES[k]) : CAT_NAMES[k];
  const trHub = h => isEn() ? (I18N_EN.global_hubs?.[h.name_cn] || h.name_cn) : h.name_cn;

  function syncChromeLang() {
    const en = isEn();
    document.documentElement.lang = en ? "en" : "zh-CN";
    document.querySelector(".brand-title").innerHTML = en
      ? `China Aviation 3D Globe <span class="globe-badge">3D WebGL</span>`
      : `中国民航 3D 球面航线地球 <span class="globe-badge">3D WebGL</span>`;
    document.querySelector(".brand-sub").textContent = en
      ? "True Great-Circle Pacific Arcs × 83 Countries 3D Lighting × CN–EU Airspace Detour"
      : "真实球面大圆跨太平洋航路 × 83 国 3D 版图点亮 × 中欧俄领空绕飞墙";
    const tabMap = en
      ? { radar86: "🌍 86-Port 3D Net", diff28: "⇄ 19 vs 26 Churn", pk: "⚔ 3D Dual PK", global_eu: "🧭 CN–EU Detour" }
      : { radar86: "🌍 86场 3D 全球网", diff28: "⇄ 19 vs 26 3D生灭", pk: "⚔ 3D 双机场PK", global_eu: "🧭 中欧 3D 绕飞墙" };
    document.querySelectorAll("#g-mode-tabs .mode-btn").forEach(b => { if (tabMap[b.dataset.mode]) b.textContent = tabMap[b.dataset.mode]; });
    document.getElementById("btn-tex").textContent = en ? (isNightTex ? "🌃 Night" : "🌍 Blue") : (isNightTex ? "🌃 夜景" : "🌍 蓝星");
    document.getElementById("btn-lbl").textContent = en ? (state.showLabels ? "🏷️ Labels:On" : "🏷️ Labels:Off") : (state.showLabels ? "🏷️ 标注:开" : "🏷️ 标注:关");
    document.getElementById("btn-spin").textContent = en ? (state.autoRotate ? "Spin:On" : "Spin:Off") : (state.autoRotate ? "自转:开" : "自转:关");
    document.getElementById("btn-tour").textContent = state.tourTimer ? (en ? "⏹ Stop" : "⏹ 停止巡礼") : (en ? "🎬 Auto Tour" : "🎬 自动巡礼");
    document.getElementById("btn-cam-cn").textContent = en ? "Asia" : "亚太";
    document.getElementById("btn-cam-pac").textContent = en ? "Pacific" : "太平洋";
    document.getElementById("btn-cam-eu").textContent = en ? "Eurasia" : "欧亚";
    document.getElementById("btn-zen").textContent = document.body.classList.contains("zen-mode") ? (en ? "Panels" : "显示") : (en ? "Full" : "全屏");
    document.getElementById("btn-lang-toggle").textContent = en ? "中文" : "EN";
    document.getElementById("lnk-2d").textContent = en ? "🗺️ 2D Radar" : "🗺️ 2D雷达";
    document.getElementById("lnk-home").textContent = en ? "🏠 Portal" : "🏠 门户";
    document.querySelector(".hud-tip").textContent = en
      ? "Drag to rotate Earth · Scroll to zoom · Click any airport pillar or city card to fly camera"
      : "提示：左键拖动旋转地球 · 滚轮缩放 · 右键平移 · 点击中国光柱或右侧城市卡片即可镜头飞跃聚焦";
  }

  // Exact mapping from Chinese country names -> world.json GeoJSON properties.name
  const CN_TO_GEO_COUNTRY = {
    "日本": "Japan",
    "韩国": "Korea",
    "朝鲜": "Dem. Rep. Korea",
    "泰国": "Thailand",
    "新加坡": "Singapore",
    "马来西亚": "Malaysia",
    "越南": "Vietnam",
    "印度尼西亚": "Indonesia",
    "菲律宾": "Philippines",
    "柬埔寨": "Cambodia",
    "老挝": "Lao PDR",
    "缅甸": "Myanmar",
    "文莱": "Brunei",
    "东帝汶": "Timor-Leste",
    "英国": "United Kingdom",
    "法国": "France",
    "德国": "Germany",
    "荷兰": "Netherlands",
    "意大利": "Italy",
    "西班牙": "Spain",
    "葡萄牙": "Portugal",
    "比利时": "Belgium",
    "卢森堡": "Luxembourg",
    "瑞士": "Switzerland",
    "奥地利": "Austria",
    "希腊": "Greece",
    "匈牙利": "Hungary",
    "塞尔维亚": "Serbia",
    "波兰": "Poland",
    "捷克": "Czech Rep.",
    "罗马尼亚": "Romania",
    "克罗地亚": "Croatia",
    "爱尔兰": "Ireland",
    "丹麦": "Denmark",
    "瑞典": "Sweden",
    "挪威": "Norway",
    "芬兰": "Finland",
    "冰岛": "Iceland",
    "俄罗斯": "Russia",
    "白俄罗斯": "Belarus",
    "蒙古": "Mongolia",
    "哈萨克斯坦": "Kazakhstan",
    "乌兹别克斯坦": "Uzbekistan",
    "吉尔吉斯斯坦": "Kyrgyzstan",
    "塔吉克斯坦": "Tajikistan",
    "土库曼斯坦": "Turkmenistan",
    "格鲁吉亚": "Georgia",
    "阿塞拜疆": "Azerbaijan",
    "阿联酋": "United Arab Emirates",
    "卡塔尔": "Qatar",
    "沙特阿拉伯": "Saudi Arabia",
    "巴林": "Bahrain",
    "科威特": "Kuwait",
    "阿曼": "Oman",
    "土耳其": "Turkey",
    "伊朗": "Iran",
    "伊拉克": "Iraq",
    "以色列": "Israel",
    "印度": "India",
    "巴基斯坦": "Pakistan",
    "孟加拉国": "Bangladesh",
    "尼泊尔": "Nepal",
    "斯里兰卡": "Sri Lanka",
    "马尔代夫": "Maldives",
    "阿富汗": "Afghanistan",
    "埃及": "Egypt",
    "阿尔及利亚": "Algeria",
    "摩洛哥": "Morocco",
    "埃塞俄比亚": "Ethiopia",
    "肯尼亚": "Kenya",
    "坦桑尼亚": "Tanzania",
    "南非": "South Africa",
    "安哥拉": "Angola",
    "美国": "United States",
    "加拿大": "Canada",
    "墨西哥": "Mexico",
    "古巴": "Cuba",
    "阿根廷": "Argentina",
    "澳大利亚": "Australia",
    "新西兰": "New Zealand",
    "巴布亚新几内亚": "Papua New Guinea",
  };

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
    "东亚": ["rgba(56, 189, 248, 0.92)", "rgba(186, 230, 253, 0.45)"],
    "东南亚": ["rgba(16, 185, 129, 0.90)", "rgba(110, 231, 183, 0.45)"],
    "欧洲": ["rgba(96, 165, 250, 0.90)", "rgba(191, 219, 254, 0.42)"],
    "欧洲/独联体": ["rgba(245, 158, 11, 0.88)", "rgba(253, 230, 138, 0.42)"],
    "北亚/远东": ["rgba(251, 191, 36, 0.88)", "rgba(254, 240, 138, 0.42)"],
    "中亚": ["rgba(245, 158, 11, 0.88)", "rgba(253, 230, 138, 0.42)"],
    "高加索": ["rgba(251, 146, 60, 0.88)", "rgba(254, 215, 170, 0.42)"],
    "东亚/北亚": ["rgba(251, 191, 36, 0.88)", "rgba(254, 240, 138, 0.42)"],
    "欧亚交界": ["rgba(251, 191, 36, 0.88)", "rgba(254, 240, 138, 0.42)"],
    "中东": ["rgba(192, 132, 252, 0.88)", "rgba(233, 213, 255, 0.42)"],
    "跨欧亚/中东": ["rgba(192, 132, 252, 0.88)", "rgba(233, 213, 255, 0.42)"],
    "南亚": ["rgba(232, 121, 249, 0.88)", "rgba(245, 208, 254, 0.42)"],
    "南亚/中亚": ["rgba(232, 121, 249, 0.88)", "rgba(245, 208, 254, 0.42)"],
    "非洲": ["rgba(244, 114, 182, 0.88)", "rgba(251, 207, 232, 0.42)"],
    "北美": ["rgba(251, 113, 133, 0.90)", "rgba(254, 205, 211, 0.45)"],
    "拉美": ["rgba(251, 113, 133, 0.90)", "rgba(254, 205, 211, 0.45)"],
    "大洋洲": ["rgba(45, 212, 191, 0.90)", "rgba(153, 246, 228, 0.45)"],
    "港澳台地区": ["rgba(248, 250, 252, 0.95)", "rgba(226, 232, 240, 0.55)"],
  };

  const apByIata = {};
  DATA.airports.forEach(a => { apByIata[a.iata] = a; });

  const state = {
    mode: "radar86", // radar86 | diff28 | pk | global_eu
    catFilter: "ALL",
    gradeFilter: "ALL",
    contFilter: "ALL",
    diffFilter: "all",
    selectedIata: "PVG",
    selectedDiffIata: "PVG",
    pkA: "PVG",
    pkB: "CAN",
    searchQuery: "",
    autoRotate: true,
    showLabels: true,
    tourTimer: null,
    tourIdx: 0,
    litCountriesA: new Set(),
    litCountriesB: new Set(),
    litCountriesShared: new Set(),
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

  // DOM
  const elLeftTitle = document.getElementById("left-title");
  const elLeftCount = document.getElementById("left-count");
  const elLeftSearch = document.getElementById("left-search");
  const elLeftFilters = document.getElementById("left-filters");
  const elLeftList = document.getElementById("left-list");
  const elRightHead = document.getElementById("right-head");
  const elRightBody = document.getElementById("right-body");
  const elLegend = document.getElementById("legend-items");
  const elTourBanner = document.getElementById("tour-banner");

  // Graceful WebGL availability check & fallback to 2D Radar Studio
  const container = document.getElementById("globe-canvas");
  const testCanvas = document.createElement("canvas");
  const hasWebGL = !!(testCanvas.getContext("webgl2") || testCanvas.getContext("webgl") || testCanvas.getContext("experimental-webgl"));
  if (!hasWebGL) {
    container.innerHTML = `<div style="position:fixed;inset:0;display:flex;align-items:center;justify-content:center;padding:24px;z-index:50">
      <div style="max-width:460px;background:rgba(10,20,40,0.95);border:1px solid #38bdf8;border-radius:14px;padding:26px 28px;text-align:center;color:#f1f5f9">
        <h2 style="margin-bottom:10px;color:#7dd3fc">当前浏览器环境未开启 WebGL 3D 硬件加速</h2>
        <p style="font-size:0.88rem;color:#cbd5e1;margin-bottom:18px">请开启浏览器硬件加速，或直接使用无需 WebGL 的 2D 动态航线雷达工作室（数据与功能完全一致）。</p>
        <a href="./route_map_studio.html" style="display:inline-block;padding:9px 18px;border-radius:8px;background:#2563eb;color:#fff;text-decoration:none;font-weight:700">前往 2D 动态航线雷达 →</a>
      </div>
    </div>`;
    return;
  }

  // Initialize 100% Offline NASA Satellite Night-Lights WebGL 3D Globe
  const worldFeatures = (WORLD.features || []).filter(f => f.properties && f.properties.name && f.properties.name !== "Antarctica");

  const globe = Globe()(container)
    .width(window.innerWidth)
    .height(window.innerHeight)
    .backgroundColor("rgba(0,0,0,0)")
    .globeImageUrl(window.EARTH_NIGHT_URL || null)
    .bumpImageUrl(window.EARTH_BUMP_URL || null)
    .showGlobe(true)
    .showAtmosphere(true)
    .atmosphereColor("#38bdf8")
    .atmosphereAltitude(0.16)
    .showGraticules(false)
    .polygonsData(worldFeatures)
    .polygonAltitude(d => {
      const n = d.properties.name;
      if (n === "China" || state.litCountriesA.has(n) || state.litCountriesB.has(n) || state.litCountriesShared.has(n)) return 0.005;
      return 0.002;
    })
    .polygonCapColor(d => {
      const n = d.properties.name;
      if (n === "China") return "rgba(56, 189, 248, 0.14)";
      if (state.litCountriesShared.has(n)) return "rgba(16, 185, 129, 0.20)";
      if (state.litCountriesA.has(n)) return "rgba(56, 189, 248, 0.16)";
      if (state.litCountriesB.has(n)) return "rgba(245, 158, 11, 0.22)";
      return "rgba(0, 0, 0, 0)";
    })
    .polygonSideColor(() => "rgba(56, 189, 248, 0.05)")
    .polygonStrokeColor(d => {
      const n = d.properties.name;
      if (n === "China") return "rgba(125, 211, 252, 0.78)";
      if (state.litCountriesShared.has(n)) return "rgba(52, 211, 153, 0.72)";
      if (state.litCountriesA.has(n)) return "rgba(56, 189, 248, 0.58)";
      if (state.litCountriesB.has(n)) return "rgba(251, 191, 36, 0.72)";
      return "rgba(120, 165, 220, 0.24)";
    })
    .polygonsTransitionDuration(200)
    .htmlElementsData([])
    .htmlLat(d => d.lat)
    .htmlLng(d => d.lng)
    .htmlAltitude(d => d.alt || 0.012)
    .htmlElement(d => {
      const el = document.createElement("div");
      el.className = "globe-lbl" + (d.cls ? " " + d.cls : "");
      el.textContent = d.text;
      return el;
    })
    .arcStartLat(d => d.startLat)
    .arcStartLng(d => d.startLng)
    .arcEndLat(d => d.endLat)
    .arcEndLng(d => d.endLng)
    .arcColor(d => d.color)
    .arcStroke(d => d.stroke || 0.28)
    .arcAltitudeAutoScale(0.24)
    .arcDashLength(d => d.dashLen != null ? d.dashLen : 0.72)
    .arcDashGap(d => d.dashGap != null ? d.dashGap : 0.24)
    .arcDashInitialGap(() => Math.random())
    .arcDashAnimateTime(d => d.animMs != null ? d.animMs : 3400)
    .arcLabel(d => d.label || "")
    .pointLat(d => d.lat)
    .pointLng(d => d.lng)
    .pointColor(d => d.color)
    .pointAltitude(d => d.alt != null ? d.alt : 0.008)
    .pointRadius(d => d.radius || 0.22)
    .pointLabel(d => d.label || "")
    .onPointClick(d => {
      if (d && d.iata) {
        if (state.mode === "radar86") {
          state.selectedIata = d.iata;
          state.contFilter = "ALL";
          renderModeRadar86(false);
        } else if (state.mode === "diff28" && DATA.diff_28[d.iata]) {
          state.selectedDiffIata = d.iata;
          renderModeDiff28(false);
        }
      }
    })
    .ringLat(d => d.lat)
    .ringLng(d => d.lng)
    .ringColor(d => () => d.color || "#38bdf8")
    .ringMaxRadius(d => d.maxR || 3.2)
    .ringPropagationSpeed(1.8)
    .ringRepeatPeriod(1100)
    .pathPoints(d => d.pts)
    .pathPointLat(p => p[1])
    .pathPointLng(p => p[0])
    .pathPointAlt(0.015)
    .pathColor(d => d.color)
    .pathStroke(2.2)
    .pathDashLength(0.14)
    .pathDashGap(0.04)
    .pathDashAnimateTime(4500)
    .pathLabel(d => d.label || "");

  // Smooth orbit controls
  const controls = globe.controls();
  controls.autoRotate = true;
  controls.autoRotateSpeed = 0.28;
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;

  // Subtle global macro region/country anchors (shown softly when labels enabled)
  const MACRO_REGION_LABELS = [
    { text: "俄罗斯", lat: 61.5, lng: 92.0, cls: "country-tag", alt: 0.006 },
    { text: "欧洲", lat: 50.0, lng: 13.0, cls: "country-tag", alt: 0.006 },
    { text: "中亚", lat: 45.0, lng: 64.0, cls: "country-tag", alt: 0.006 },
    { text: "中东", lat: 25.5, lng: 46.0, cls: "country-tag", alt: 0.006 },
    { text: "印度", lat: 21.5, lng: 79.0, cls: "country-tag", alt: 0.006 },
    { text: "非洲", lat: 6.0, lng: 22.0, cls: "country-tag", alt: 0.006 },
    { text: "澳大利亚", lat: -25.0, lng: 134.0, cls: "country-tag", alt: 0.006 },
    { text: "美国", lat: 39.5, lng: -98.0, cls: "country-tag", alt: 0.006 },
    { text: "加拿大", lat: 56.0, lng: -106.0, cls: "country-tag", alt: 0.006 },
    { text: "南美洲", lat: -15.0, lng: -58.0, cls: "country-tag", alt: 0.006 },
  ];

  // Spatial anti-overlap declutterer: keeps hub labels + up to maxN well-spaced Chinese city labels
  function buildDeclutteredLabels(hubItems, destRoutes, maxN) {
    if (!state.showLabels) return [];
    const macro = MACRO_REGION_LABELS.map(m => ({ ...m, text: isEn() ? (I18N_EN.macro_regions?.[m.text] || m.text) : m.text }));
    const out = [...macro, ...hubItems];
    const placed = hubItems.map(h => [h.lng, h.lat]);
    const minDeg = destRoutes.length > 35 ? 11.0 : 5.5;
    let count = 0;
    for (const r of destRoutes) {
      if (count >= maxN) break;
      const [lng, lat] = r.coord;
      const tooClose = placed.some(([plng, plat]) => Math.hypot(lng - plng, lat - plat) < minDeg);
      if (tooClose) continue;
      placed.push([lng, lat]);
      out.push({ text: isEn() ? trCity(r.city).split(" - ")[0].split(" (")[0] : r.city.split("（")[0], lat, lng, alt: 0.012 });
      count++;
    }
    return out;
  }

  function refreshPolygons() {
    globe
      .polygonAltitude(globe.polygonAltitude())
      .polygonCapColor(globe.polygonCapColor())
      .polygonStrokeColor(globe.polygonStrokeColor());
  }

  function flyTo(lat, lng, altitude, ms) {
    globe.pointOfView({ lat, lng, altitude: altitude || 1.95 }, ms != null ? ms : 950);
  }

  // =========================================================================
  // MODE 1: 86 AIRPORTS 3D GLOBE NETWORK + 3D COUNTRY LIGHTING
  // =========================================================================
  function renderModeRadar86(keepCam) {
    const ap = apByIata[state.selectedIata] || DATA.airports[0];

    const en = isEn();
    elLeftTitle.textContent = en ? "86 China Intl & Port Airports" : "全国 86 座国际/口岸机场";
    elLeftSearch.placeholder = en ? "Search airport/IATA/province/grade (PVG, 4F, Dali)..." : "搜索机场/三字码/省份/等级，如 PVG、4F、大理...";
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

    const visibleRoutes = ap.routes.filter(r => matchContBucket(r.cont, state.contFilter));
    const ctrySet = new Set(ap.routes.filter(r => r.cont !== "港澳台地区").map(r => r.country));

    // Light up all reached countries in 3D!
    state.litCountriesA = new Set();
    state.litCountriesB = new Set();
    state.litCountriesShared = new Set();
    visibleRoutes.forEach(r => {
      const geoName = CN_TO_GEO_COUNTRY[r.country];
      if (geoName) state.litCountriesA.add(geoName);
    });
    refreshPolygons();

    elRightHead.innerHTML = `
      <div class="rh-top"><span class="ri-badge c-${ap.cat}">${trCat(ap.cat)}</span><span class="rh-code">${ap.iata}</span><span class="rh-code" style="background:rgba(16,185,129,0.22);color:#6ee7b7">${ap.grade || "4C"}${en ? "" : "级"}</span></div>
      <div class="rh-title" style="margin-top:5px">${trAp(ap)}</div>
      <div style="font-size:0.74rem;color:#94a3b8;margin-top:2px">${trProv(ap.prov)} ｜ ${en ? `3D Lit Countries: <strong>${ctrySet.size}</strong>` : `${ap.pax} ｜ 3D点亮全球 <strong>${ctrySet.size}</strong> 国`}</div>
      <div class="rh-kpi-grid">
        <div class="kpi-box"><div class="kpi-val">${ctrySet.size} / ${ap.f_cnt}</div><div class="kpi-lbl">${en ? "Foreign Ctry / Cities" : "外国国家 / 城市"}</div></div>
        <div class="kpi-box"><div class="kpi-val">${ap.r_cnt}</div><div class="kpi-lbl">${en ? "HK/Macau/TW" : "港澳台地区"}</div></div>
        <div class="kpi-box"><div class="kpi-val">${ap.cargo ? (en ? "Active" : "常态运行") : (en ? "None" : "无")}</div><div class="kpi-lbl">${en ? "Intl All-Cargo" : "国际全货机"}</div></div>
      </div>
    `;

    const contBuckets = en
      ? [["ALL", `All(${ap.routes.length})`], ["东亚", "East Asia"], ["东南亚", "SE Asia"], ["欧洲", "Europe"], ["俄中亚", "RU/CA"], ["中东非洲", "ME/AF/SA"], ["美洲澳新", "AM/OC"], ["港澳台", "HMT"]]
      : [["ALL", `全部(${ap.routes.length})`], ["东亚", "东亚"], ["东南亚", "东南亚"], ["欧洲", "欧洲"], ["俄中亚", "俄蒙中亚"], ["中东非洲", "中东南亚非"], ["美洲澳新", "美洲澳新"], ["港澳台", "港澳台"]];
    const contBar = ap.routes.length ? `<div class="cont-filter-bar">${contBuckets.map(([k, lbl]) => `<button class="cont-pill ${state.contFilter === k ? "active" : ""}" data-cont="${k}">${lbl}</button>`).join("")}</div>` : "";

    const byCont = {};
    visibleRoutes.forEach(r => { (byCont[r.cont] = byCont[r.cont] || []).push(r); });
    let rHtml = "";
    Object.keys(byCont).forEach(cont => {
      rHtml += `<div class="group-title"><span>${trCont(cont)}</span><span>${byCont[cont].length} ${en ? "cities" : "城"}</span></div>`;
      byCont[cont].forEach(r => {
        rHtml += `
          <div class="city-row" data-lon="${r.coord[0]}" data-lat="${r.coord[1]}">
            <div class="cr-top"><span class="cr-city">${trCtry(r.country)} · ${trCity(r.city)}</span><span class="cr-dist">${r.dist_km.toLocaleString()} km</span></div>
            ${en ? "" : `<div class="cr-geo">${r.geo}</div>`}
            <div class="cr-airlines"><strong>${en ? "Carriers:" : "航司："}</strong>${r.airlines.map(trAl).join(en ? ", " : "、")}</div>
            ${en ? "" : `<div class="cr-freq">${r.freq}</div>`}
          </div>`;
      });
    });
    if (!ap.routes.length) rHtml = `<div class="info-card rose">${en ? "<strong>0 Scheduled Intl Routes in 2026:</strong> Named 'International Airport' on paper, but zero scheduled foreign passenger or cargo flights." : "<strong>2026 常态境外航线 = 0：</strong>整颗 3D 地球除中国外无任何外国版图被点亮——典型的挂牌空壳国际机场。"}</div>`;

    elRightBody.innerHTML = en
      ? `${contBar}${rHtml}`
      : `<div class="info-card"><strong>2026 国际航班频次：</strong>${ap.freq_band}<br/><span style="color:#94a3b8">${ap.freq_detail}</span></div>
         <div class="info-card ${ap.cat === "1E" ? "rose" : (ap.cat === "2A" ? "emerald" : "amber")}"><strong>逐座深度解读：</strong>${ap.interp}</div>
         ${contBar}${rHtml}`;

    elLegend.innerHTML = en
      ? `<span class="leg-item"><span class="leg-dot" style="background:#38bdf8"></span>3D Lit Countries (${state.litCountriesA.size})</span>
         <span class="leg-item"><span class="leg-line" style="background:#f43f5e"></span>Trans-Pacific / Americas</span>
         <span class="leg-item"><span class="leg-line" style="background:#10b981"></span>SE Asia / Oceania</span>
         <span class="leg-item"><span class="leg-line" style="background:#3b82f6"></span>Europe Direct</span>`
      : `<span class="leg-item"><span class="leg-dot" style="background:#38bdf8"></span>3D高亮抬升版图：该机场已点亮国家 (${state.litCountriesA.size}国)</span>
         <span class="leg-item"><span class="leg-line" style="background:#f43f5e"></span>跨北太平洋/美洲真实球面大圆</span>
         <span class="leg-item"><span class="leg-line" style="background:#10b981"></span>东南亚/澳新</span>
         <span class="leg-item"><span class="leg-line" style="background:#3b82f6"></span>中欧直穿</span>`;

    const arcs = visibleRoutes.map(r => ({
      startLat: ap.coord[1],
      startLng: ap.coord[0],
      endLat: r.coord[1],
      endLng: r.coord[0],
      color: CONT_COLORS[r.cont] || ["#38bdf8", "#bae6fd"],
      stroke: visibleRoutes.length > 45 ? 0.24 : 0.42,
      label: `<div style="background:rgba(6,14,28,0.94);border:1px solid #38bdf8;border-radius:8px;padding:8px 11px;font-family:Microsoft YaHei,sans-serif;font-size:12px;color:#f1f5f9">
        <div style="font-weight:800;color:#38bdf8">✈ ${trApShort(ap)}(${ap.iata}) ⟶ ${trCity(r.city)}</div>
        <div>${en ? "Country:" : "目的国家："}<strong>${trCtry(r.country)}</strong>（${trCont(r.cont)}）｜ ${r.dist_km.toLocaleString()} km</div>
        ${en ? "" : `<div style="color:#94a3b8;margin:2px 0">${r.geo}</div>`}
        <div>${en ? "Carriers:" : "执飞航司："}${r.airlines.map(trAl).join(en ? ", " : "、")}</div>
      </div>`,
    }));

    const pts = [
      ...DATA.airports.map(a => ({
        iata: a.iata,
        lat: a.coord[1],
        lng: a.coord[0],
        color: a.iata === ap.iata ? "#ffffff" : CAT_COLORS[a.cat],
        alt: a.iata === ap.iata ? 0.022 : 0.008,
        radius: a.iata === ap.iata ? 0.38 : 0.16,
        label: `<div style="background:rgba(6,14,28,0.92);border:1px solid #38bdf8;border-radius:6px;padding:6px 9px;font-size:12px;color:#fff">
          <strong>${trAp(a)} (${a.iata} · ${a.grade || "4C"})</strong><br/>
          ${trCat(a.cat)} ｜ ${en ? `Intl ${a.f_cnt} + HMT ${a.r_cnt}` : `外国 ${a.f_cnt} 城 + 港澳台 ${a.r_cnt} 城`}
        </div>`,
      })),
      ...visibleRoutes.map(r => ({
        lat: r.coord[1],
        lng: r.coord[0],
        color: (CONT_COLORS[r.cont] && CONT_COLORS[r.cont][0]) || "#38bdf8",
        alt: 0.007,
        radius: 0.18,
        label: `<div style="background:rgba(6,14,28,0.94);border:1px solid #38bdf8;border-radius:6px;padding:6px 9px;font-size:12px;color:#fff">
          <strong>${trCity(r.city)}</strong> · ${trCtry(r.country)}
        </div>`,
      })),
    ];

    const hubLabel = [{ text: `${trApShort(ap)} ${ap.iata}`, lat: ap.coord[1], lng: ap.coord[0], cls: "hub", alt: 0.028 }];
    const labels = buildDeclutteredLabels(hubLabel, visibleRoutes, 20);

    globe
      .pathsData([])
      .arcsData(arcs)
      .pointsData(pts)
      .ringsData([{ lat: ap.coord[1], lng: ap.coord[0], color: "#38bdf8", maxR: 4.2 }])
      .htmlElementsData(labels);

    if (!keepCam) {
      flyTo(Math.max(12, ap.coord[1] - 4), ap.coord[0] - 8, visibleRoutes.length > 20 ? 2.05 : 1.55, 950);
    }
  }

  // =========================================================================
  // MODE 2: 2019 vs 2026 3D DIFF
  // =========================================================================
  function renderModeDiff28(keepCam) {
    const en = isEn();
    const diffKeys = Object.keys(DATA.diff_28);
    if (!DATA.diff_28[state.selectedDiffIata]) state.selectedDiffIata = diffKeys[0];
    const iata = state.selectedDiffIata;
    const ap = apByIata[iata] || DATA.airports[0];
    const diff = DATA.diff_28[iata];

    elLeftTitle.textContent = en ? "28 Hubs: 2019 vs 2026 Churn" : "28座代表机场 19 vs 26 3D生灭";
    elLeftSearch.placeholder = en ? "Search 28 hubs (PVG, Hefei, Nanchang)..." : "搜索28座机场，如 PVG、合肥、南昌...";
    elLeftFilters.innerHTML = `<span class="chip active">${en ? "Red=Lost · Green=New · Blue=Retained" : "红=消失 · 绿=2026新增 · 蓝=留存"}</span>`;

    const q = state.searchQuery.trim().toLowerCase();
    const listAps = diffKeys.map(k => apByIata[k]).filter(Boolean).filter(a => !q || (a.name + trAp(a) + a.iata + a.prov + trProv(a.prov)).toLowerCase().includes(q));
    elLeftCount.textContent = listAps.length;
    elLeftList.innerHTML = listAps.map(a => {
      const df = DATA.diff_28[a.iata];
      return `<div class="roster-item ${a.iata === iata ? "active" : ""}" data-diff-iata="${a.iata}">
        <div class="ri-left"><div class="ri-name">${trAp(a)} (${a.iata})</div><div class="ri-sub">${en ? `Ret ${df.retained.length} · <span style="color:#fb7185">Lost ${df.lost.length}</span> · <span style="color:#34d399">New ${df.new.length}</span>` : `存${df.retained.length} · <span style="color:#fb7185">亡${df.lost.length}</span> · <span style="color:#34d399">新${df.new.length}</span>`}</div></div>
        <span class="ri-badge c-${a.cat}">${a.cat}</span>
      </div>`;
    }).join("");

    state.litCountriesA = new Set();
    state.litCountriesB = new Set();
    state.litCountriesShared = new Set();
    diff.new.forEach(r => { const g = CN_TO_GEO_COUNTRY[r.country]; if (g) state.litCountriesShared.add(g); });
    diff.retained.forEach(r => { const g = CN_TO_GEO_COUNTRY[r.country]; if (g && !state.litCountriesShared.has(g)) state.litCountriesA.add(g); });
    refreshPolygons();

    elRightHead.innerHTML = `
      <div class="rh-top"><span class="ri-badge c-${ap.cat}">${en ? "2019 vs 2026 Route Churn" : "3D 航线生灭对比"}</span><span class="rh-code">${ap.iata}</span></div>
      <div class="rh-title" style="margin-top:5px">${trAp(ap)}</div>
      <div class="rh-kpi-grid">
        <div class="kpi-box"><div class="kpi-val" style="color:#60a5fa">${diff.retained.length}</div><div class="kpi-lbl">${en ? "Retained" : "稳健留存"}</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#fb7185">-${diff.lost.length}</div><div class="kpi-lbl">${en ? "Lost by 2026" : "2026已消失"}</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#34d399">+${diff.new.length}</div><div class="kpi-lbl">${en ? "New in 2026" : "2026新增爆发"}</div></div>
      </div>
    `;

    const pillBar = `<div class="diff-pill-bar">
      <button class="diff-pill ${state.diffFilter === "all" ? "active" : ""}" data-df="all">${en ? "All" : "全部"}</button>
      <button class="diff-pill ${state.diffFilter === "lost" ? "active" : ""}" data-df="lost" style="color:#fda4af">${en ? "Lost" : "消失"}(${diff.lost.length})</button>
      <button class="diff-pill ${state.diffFilter === "new" ? "active" : ""}" data-df="new" style="color:#6ee7b7">${en ? "New" : "新增"}(${diff.new.length})</button>
      <button class="diff-pill ${state.diffFilter === "retained" ? "active" : ""}" data-df="retained" style="color:#93c5fd">${en ? "Retained" : "留存"}(${diff.retained.length})</button>
    </div>`;

    const mkSec = (arr, title, col) => !arr.length ? "" : `<div class="group-title" style="color:${col}"><span>${title}</span><span>${arr.length}</span></div>` +
      arr.map(r => `<div class="city-row" data-lon="${r.coord[0]}" data-lat="${r.coord[1]}"><div class="cr-top"><span class="cr-city">${trCtry(r.country)} · ${trCity(r.city)}</span><span class="cr-dist">${r.dist_km.toLocaleString()} km</span></div>${en ? "" : `<div class="cr-geo">${r.geo}</div>`}</div>`).join("");

    elRightBody.innerHTML = pillBar +
      ((state.diffFilter === "all" || state.diffFilter === "lost") ? mkSec(diff.lost, en ? "✕ Disappeared (2019 → 2026)" : "✕ 2019有 → 2026已消失", "#fb7185") : "") +
      ((state.diffFilter === "all" || state.diffFilter === "new") ? mkSec(diff.new, en ? "✦ New Routes (2026)" : "✦ 2026新增爆发", "#34d399") : "") +
      ((state.diffFilter === "all" || state.diffFilter === "retained") ? mkSec(diff.retained, en ? "● Retained (2019–2026)" : "● 2019–2026留存", "#60a5fa") : "");

    elLegend.innerHTML = en
      ? `<span class="leg-item"><span class="leg-line" style="background:#f43f5e"></span>Red: Lost by 2026</span>
         <span class="leg-item"><span class="leg-line" style="background:#10b981"></span>Green: New in 2026</span>
         <span class="leg-item"><span class="leg-line" style="background:#3b82f6"></span>Blue: Retained</span>`
      : `<span class="leg-item"><span class="leg-line" style="background:#f43f5e"></span>红弧：2019→2026已消失</span>
         <span class="leg-item"><span class="leg-line" style="background:#10b981"></span>绿动效：2026新增爆发</span>
         <span class="leg-item"><span class="leg-line" style="background:#3b82f6"></span>蓝弧：稳健留存</span>`;

    const arcs = [];
    const pushArcs = (arr, col, stroke, anim) => arr.forEach(r => arcs.push({
      startLat: ap.coord[1], startLng: ap.coord[0], endLat: r.coord[1], endLng: r.coord[0],
      color: col, stroke, animMs: anim,
      label: `<div style="background:rgba(6,14,28,0.94);border:1px solid #38bdf8;border-radius:7px;padding:7px 10px;font-size:12px;color:#fff"><strong>${ap.name} ⟶ ${r.city} (${r.country})</strong><br/>${r.geo}</div>`,
    }));
    if (state.diffFilter === "all" || state.diffFilter === "retained") pushArcs(diff.retained, ["#3b82f6", "#60a5fa"], 0.35, 3600);
    if (state.diffFilter === "all" || state.diffFilter === "lost") pushArcs(diff.lost, ["#f43f5e", "#fda4af"], 0.55, 0);
    if (state.diffFilter === "all" || state.diffFilter === "new") pushArcs(diff.new, ["#10b981", "#6ee7b7"], 0.78, 2200);

    globe.pathsData([]).arcsData(arcs).pointsData([{ iata: ap.iata, lat: ap.coord[1], lng: ap.coord[0], color: "#ffffff", alt: 0.022, radius: 0.38 }]).ringsData([{ lat: ap.coord[1], lng: ap.coord[0], color: "#38bdf8", maxR: 4.2 }]).htmlElementsData(buildDeclutteredLabels([{ text: `${ap.name.replace("国际机场", "")} ${ap.iata}`, lat: ap.coord[1], lng: ap.coord[0], cls: "hub", alt: 0.028 }], [...diff.new, ...diff.lost], 18));
    if (!keepCam) flyTo(ap.coord[1], ap.coord[0] - 12, 2.05, 950);
  }

  // =========================================================================
  // MODE 3: 3D DUAL-AIRPORT PK
  // =========================================================================
  function renderModePK(keepCam) {
    const apA = apByIata[state.pkA] || DATA.airports[0];
    const apB = apByIata[state.pkB] || DATA.airports[1];

    elLeftTitle.textContent = "3D 双机场同屏 PK";
    elLeftSearch.placeholder = "选择下方经典对决或自由配对";
    elLeftFilters.innerHTML = `<span class="chip active">蓝=A独有 · 橙=B独有 · 绿=共同点亮</span>`;
    elLeftCount.textContent = "PK";

    const optsHtml = DATA.airports.map(a => `<option value="${a.iata}">${a.name} (${a.iata}) · 外国${a.f_cnt}</option>`).join("");
    const presets = [
      ["PVG", "CAN", "上海浦东 vs 广州白云（国际双王）"],
      ["PEK", "PKX", "北京首都 vs 北京大兴（北京双场）"],
      ["TFU", "CKG", "成都天府 vs 重庆江北（成渝双核）"],
      ["SZX", "CAN", "深圳宝安 vs 广州白云（大湾区双雄）"],
      ["DLU", "HSN", "大理凤仪(无名) vs 舟山普陀山(空壳)"],
    ];
    elLeftList.innerHTML = `<div class="pk-select-box">
      <div><label style="color:#38bdf8">● 蓝方机场 A</label><select id="g-pk-a">${optsHtml}</select></div>
      <div><label style="color:#f59e0b">● 橙方机场 B</label><select id="g-pk-b">${optsHtml}</select></div>
      <div style="font-size:0.74rem;font-weight:800;color:#94a3b8;margin-top:4px">经典对决：</div>
      <div>${presets.map(([a, b, lbl]) => `<button class="pk-preset-btn" data-pka="${a}" data-pkb="${b}">${lbl}</button>`).join("")}</div>
    </div>`;
    document.getElementById("g-pk-a").value = apA.iata;
    document.getElementById("g-pk-b").value = apB.iata;
    document.getElementById("g-pk-a").addEventListener("change", e => { state.pkA = e.target.value; renderModePK(false); });
    document.getElementById("g-pk-b").addEventListener("change", e => { state.pkB = e.target.value; renderModePK(false); });
    elLeftList.querySelectorAll(".pk-preset-btn").forEach(btn => btn.addEventListener("click", () => { state.pkA = btn.dataset.pka; state.pkB = btn.dataset.pkb; renderModePK(false); }));

    const mapA = new Map(apA.routes.map(r => [r.city, r]));
    const mapB = new Map(apB.routes.map(r => [r.city, r]));
    const onlyA = [], onlyB = [], shared = [];
    mapA.forEach((r, c) => { if (mapB.has(c)) shared.push(r); else onlyA.push(r); });
    mapB.forEach((r, c) => { if (!mapA.has(c)) onlyB.push(r); });
    const jaccard = Math.round((shared.length / Math.max(1, onlyA.length + onlyB.length + shared.length)) * 100);

    state.litCountriesA = new Set();
    state.litCountriesB = new Set();
    state.litCountriesShared = new Set();
    shared.forEach(r => { const g = CN_TO_GEO_COUNTRY[r.country]; if (g) state.litCountriesShared.add(g); });
    onlyA.forEach(r => { const g = CN_TO_GEO_COUNTRY[r.country]; if (g && !state.litCountriesShared.has(g)) state.litCountriesA.add(g); });
    onlyB.forEach(r => { const g = CN_TO_GEO_COUNTRY[r.country]; if (g && !state.litCountriesShared.has(g)) state.litCountriesB.add(g); });
    refreshPolygons();

    elRightHead.innerHTML = `
      <div class="rh-top"><span class="ri-badge c-1A">3D 双场 PK</span><span class="rh-code">重合度 ${jaccard}%</span></div>
      <div class="rh-title" style="margin-top:5px"><span style="color:#38bdf8">${apA.name}</span> vs <span style="color:#f59e0b">${apB.name}</span></div>
      <div class="rh-kpi-grid">
        <div class="kpi-box"><div class="kpi-val" style="color:#38bdf8">${onlyA.length}</div><div class="kpi-lbl">${apA.iata} 独有</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#34d399">${shared.length}</div><div class="kpi-lbl">共同重叠</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#fbbf24">${onlyB.length}</div><div class="kpi-lbl">${apB.iata} 独有</div></div>
      </div>
    `;
    const mkM = (arr, t, c) => !arr.length ? "" : `<div class="group-title" style="color:${c}"><span>${t}</span><span>${arr.length}城</span></div>` +
      arr.map(r => `<div class="city-row" data-lon="${r.coord[0]}" data-lat="${r.coord[1]}"><div class="cr-top"><span class="cr-city">${r.country} · ${r.city}</span><span class="cr-dist">${r.cont}</span></div><div class="cr-geo">${r.geo}</div></div>`).join("");
    elRightBody.innerHTML = mkM(onlyA, `● ${apA.name} 独有航点`, "#38bdf8") + mkM(onlyB, `● ${apB.name} 独有航点`, "#fbbf24") + mkM(shared, `● 两场共同重叠`, "#34d399");

    elLegend.innerHTML = `
      <span class="leg-item"><span class="leg-line" style="background:#38bdf8"></span>蓝弧/蓝国：${apA.name}独有</span>
      <span class="leg-item"><span class="leg-line" style="background:#f59e0b"></span>橙弧/橙国：${apB.name}独有</span>
      <span class="leg-item"><span class="leg-line" style="background:#10b981"></span>绿弧/绿国：两场共享</span>
    `;

    const arcs = [
      ...shared.map(r => ({ startLat: apA.coord[1], startLng: apA.coord[0], endLat: r.coord[1], endLng: r.coord[0], color: ["#10b981", "#34d399"], stroke: 0.35, animMs: 3600 })),
      ...onlyA.map(r => ({ startLat: apA.coord[1], startLng: apA.coord[0], endLat: r.coord[1], endLng: r.coord[0], color: ["#38bdf8", "#7dd3fc"], stroke: 0.65, animMs: 2500 })),
      ...onlyB.map(r => ({ startLat: apB.coord[1], startLng: apB.coord[0], endLat: r.coord[1], endLng: r.coord[0], color: ["#f59e0b", "#fde68a"], stroke: 0.65, animMs: 2700 })),
    ];
    globe.pathsData([]).arcsData(arcs).pointsData([
      { iata: apA.iata, lat: apA.coord[1], lng: apA.coord[0], color: "#38bdf8", alt: 0.022, radius: 0.38 },
      { iata: apB.iata, lat: apB.coord[1], lng: apB.coord[0], color: "#f59e0b", alt: 0.022, radius: 0.38 },
    ]).ringsData([
      { lat: apA.coord[1], lng: apA.coord[0], color: "#38bdf8", maxR: 4.0 },
      { lat: apB.coord[1], lng: apB.coord[0], color: "#f59e0b", maxR: 4.0 },
    ]).htmlElementsData(buildDeclutteredLabels([
      { text: `A: ${apA.name.replace("国际机场", "")}`, lat: apA.coord[1], lng: apA.coord[0], cls: "hub", alt: 0.028 },
      { text: `B: ${apB.name.replace("国际机场", "")}`, lat: apB.coord[1], lng: apB.coord[0], cls: "hub", alt: 0.028 },
    ], [...onlyA, ...onlyB], 16));
    if (!keepCam) flyTo(26, 95, 2.05, 950);
  }

  // =========================================================================
  // MODE 4: 3D CHINA-EUROPE RUSSIAN AIRSPACE DETOUR & GLOBAL HUBS
  // =========================================================================
  function renderModeGlobalEU(keepCam) {
    const en = isEn();
    const hubs = DATA.global_hubs || [];
    const ce = DATA.cn_eu_corridor || { routes: [] };

    elLeftTitle.textContent = en ? "Global 24 Mega-Hubs Benchmark" : "全球 24 大超级枢纽对标";
    elLeftSearch.placeholder = en ? "Search global hub (Frankfurt, Dubai, LHR)..." : "搜索全球枢纽，如 法兰克福、迪拜、LHR...";
    elLeftFilters.innerHTML = `<span class="chip active">${en ? "4,038 Global Airports · 90.1% CN Share on CN–EU" : "全球4,038机场同源库 · 中欧90.1%中方垄断"}</span>`;
    const q = state.searchQuery.trim().toLowerCase();
    const filteredHubs = hubs.filter(h => !q || (h.name_cn + trHub(h) + h.iata + h.region + (h.country || "")).toLowerCase().includes(q));
    elLeftCount.textContent = filteredHubs.length;
    elLeftList.innerHTML = filteredHubs.map((h, i) => `
      <div class="roster-item" data-hub-lon="${h.coord[0]}" data-hub-lat="${h.coord[1]}">
        <div class="ri-left"><div class="ri-name">${i + 1}. ${trHub(h)} (${h.iata})</div><div class="ri-sub">${en ? `Intl ${h.intl_dests} (${h.intl_share_pct}%) · Dom ${h.domestic_dests} · Avg ${(h.avg_intl_min/60).toFixed(1)}h` : `国际${h.intl_dests}城(${h.intl_share_pct}%) · 国内${h.domestic_dests} · 均飞${h.avg_intl_min}分`}</div></div>
        <span class="ri-badge ${h.region === "中国内地" ? "c-1A" : "c-1C"}">${en ? h.iata : h.region.slice(0, 2)}</span>
      </div>
    `).join("");

    const EU_NAME_FIX = { "Czechia": "Czech Rep.", "Czech Republic": "Czech Rep.", "Republic of Serbia": "Serbia" };
    state.litCountriesA = new Set();
    state.litCountriesB = new Set(["Russia"]); // Highlight Russia as the airspace barrier!
    state.litCountriesShared = new Set();
    (ce.routes || []).forEach(r => {
      if (r.to_country) state.litCountriesA.add(EU_NAME_FIX[r.to_country] || r.to_country);
    });
    refreshPolygons();

    elRightHead.innerHTML = `
      <div class="rh-top"><span class="ri-badge c-1E">3D 欧亚领空博弈</span><span class="rh-code">中方占 90.1%</span></div>
      <div class="rh-title" style="margin-top:5px">中欧 3D 俄领空绕飞墙</div>
      <div class="rh-kpi-grid">
        <div class="kpi-box"><div class="kpi-val" style="color:#38bdf8">${ce.cn_only_pairs || 102}/${ce.total_city_pairs || 115}</div><div class="kpi-lbl">中方独家直飞</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#34d399">${ce.cn_carrier_share_pct || 90.1}%</div><div class="kpi-lbl">中方承运份额</div></div>
        <div class="kpi-box"><div class="kpi-val" style="color:#fb7185">+2~4h</div><div class="kpi-lbl">欧方南绕增耗</div></div>
      </div>
    `;
    elRightBody.innerHTML = `
      <div class="info-card rose"><strong>在 3D 地球上看懂俄罗斯领空成本墙：</strong><br/>图中<strong>琥珀色抬升的俄罗斯广袤领空</strong>正横亘在中欧之间。<strong>蓝色 3D 大圆弧线</strong>是中方航司 102 条直穿西伯利亚的捷径；而<strong>红色 3D 折线</strong>是欧洲航司被迫南绕土耳其—高加索—中亚的真实绕飞走廊（多耗 2–4 小时航时与巨额航油）。</div>
      <div class="info-card"><strong>中欧枢纽结构真相：</strong>法兰克福(275国际/均飞5.1h)、阿姆斯特丹(269国际/4.8h)靠申根小国跨界；上海浦东(102国际/均飞8.2h)与纽约肯尼迪(120国际/8.1h)才是同级大陆巨无霸！</div>
    `;

    elLegend.innerHTML = `
      <span class="leg-item"><span class="leg-line" style="background:#38bdf8"></span>蓝3D大圆：中方直穿西伯利亚 (${ce.cn_only_pairs || 102}条)</span>
      <span class="leg-item"><span class="leg-line" style="background:#f43f5e"></span>红3D折线：欧方南绕土耳其-高加索-中亚 (+2~4h)</span>
      <span class="leg-item"><span class="leg-dot" style="background:#f59e0b"></span>琥珀高亮版图：俄罗斯禁飞领空区</span>
    `;

    const arcs = (ce.routes || []).map(r => ({
      startLat: r.from_coord[1], startLng: r.from_coord[0], endLat: r.to_coord[1], endLng: r.to_coord[0],
      color: r.dominance === "cn_only" ? ["#38bdf8", "#bae6fd"] : ["#f59e0b", "#fde68a"],
      stroke: r.dominance === "cn_only" ? 0.48 : 0.75,
      animMs: 2600,
      label: `<div style="background:rgba(6,14,28,0.94);border:1px solid #38bdf8;border-radius:7px;padding:7px 10px;font-size:12px;color:#fff"><strong>${r.from_city}(${r.from_iata}) ⟶ ${r.to_city}(${r.to_iata})</strong><br/>排班时长：${r.min} 分钟 ｜ 距离：${r.km} km</div>`,
    }));

    const detours = [
      {
        pts: [[-0.45, 51.47], [16.5, 46.5], [29.0, 41.2], [44.8, 41.7], [55.0, 41.5], [77.0, 42.5], [100.0, 38.0], [121.8, 31.14]],
        color: "#f43f5e",
        label: `<div style="background:rgba(6,14,28,0.94);border:1px solid #f43f5e;border-radius:7px;padding:7px 10px;font-size:12px;color:#fda4af"><strong>欧洲航司被迫南绕路径演示：伦敦 → 土耳其 → 高加索 → 中亚 → 上海</strong></div>`,
      },
      {
        pts: [[8.56, 50.03], [22.0, 44.0], [34.0, 40.5], [50.0, 40.4], [69.2, 41.2], [87.6, 43.8], [116.6, 40.07]],
        color: "#fb7185",
        label: `<div style="background:rgba(6,14,28,0.94);border:1px solid #f43f5e;border-radius:7px;padding:7px 10px;font-size:12px;color:#fda4af"><strong>欧洲航司被迫南绕路径演示：法兰克福 → 黑海以南 → 巴库 → 新疆 → 北京</strong></div>`,
      },
    ];

    const hubPts = hubs.map(h => ({
      lat: h.coord[1], lng: h.coord[0],
      color: h.region === "中国内地" ? "#38bdf8" : (h.region.includes("欧洲") ? "#f59e0b" : "#10b981"),
      alt: Math.min(0.11, h.intl_dests / 2400),
      radius: 0.36,
      label: `<div style="background:rgba(6,14,28,0.92);border:1px solid #38bdf8;border-radius:6px;padding:6px 9px;font-size:12px;color:#fff"><strong>${h.name_cn} (${h.iata})</strong><br/>国际 ${h.intl_dests} 城 (${h.intl_share_pct}%) ｜ 国内 ${h.domestic_dests} 城</div>`,
    }));

    const euLabels = state.showLabels ? [
      ...MACRO_REGION_LABELS,
      ...hubs.slice(0, 12).map(h => ({ text: `${h.name_cn} ${h.iata}`, lat: h.coord[1], lng: h.coord[0], cls: h.region === "中国内地" ? "hub" : "", alt: 0.02 })),
    ] : [];
    globe.arcsData(arcs).pathsData(detours).pointsData(hubPts).ringsData([]).htmlElementsData(euLabels);
    if (!keepCam) flyTo(48, 66, 1.75, 1100);

    elLeftList.querySelectorAll(".roster-item").forEach(el => {
      el.addEventListener("click", () => flyTo(parseFloat(el.dataset.hubLat), parseFloat(el.dataset.hubLon), 1.45, 900));
    });
  }

  function renderCurrentMode(keepCam) {
    if (state.mode === "radar86") renderModeRadar86(keepCam);
    else if (state.mode === "diff28") renderModeDiff28(keepCam);
    else if (state.mode === "pk") renderModePK(keepCam);
    else if (state.mode === "global_eu") renderModeGlobalEU(keepCam);
  }

  // Cinematic Auto-Tour
  const TOUR_STOPS = [
    ["PVG", "第 1 站：上海浦东 (PVG · 4F) —— 点亮全球 50 国 97 城，跨北太平洋与欧亚双向爆发！"],
    ["CAN", "第 2 站：广州白云 (CAN · 4F) —— 全球南方与澳新非洲第一超级门户，点亮 47 国 87 城！"],
    ["SZX", "第 3 站：深圳宝安 (SZX) —— 硬科技出海杀出墨西哥城、布达佩斯与欧洲 7 城！"],
    ["WNZ", "第 4 站：温州龙湾 (WNZ) —— 全国唯一靠侨乡刚需稳飞欧洲宽体洲际线的地级市！"],
    ["DLU", "第 5 站：大理凤仪 (DLU) —— 名字不带“国际”，却靠临时口岸反超 32 座挂牌国际机场！"],
    ["KHN", "第 6 站：南昌昌北 (KHN) —— 省会国际机场空心化样本，整颗地球只点亮 1 个泰国！"],
    ["HSN", "第 7 站：舟山普陀山 (HSN) —— 2024 刚改名国际机场，2026 零境外正班，地球全暗！"],
  ];

  function stopTour() {
    if (state.tourTimer) { clearInterval(state.tourTimer); state.tourTimer = null; }
    elTourBanner.classList.remove("show");
    const btn = document.getElementById("btn-tour");
    btn.classList.remove("active");
    btn.textContent = "🎬 自动巡礼";
  }

  document.getElementById("btn-tour").addEventListener("click", function () {
    if (state.tourTimer) { stopTour(); return; }
    state.mode = "radar86";
    document.querySelectorAll(".mode-btn").forEach(b => b.classList.toggle("active", b.dataset.mode === "radar86"));
    state.tourIdx = 0;
    this.classList.add("active");
    this.textContent = "⏹ 停止巡礼";
    const step = () => {
      const [iata, caption] = TOUR_STOPS[state.tourIdx % TOUR_STOPS.length];
      state.selectedIata = iata;
      state.contFilter = "ALL";
      elTourBanner.textContent = caption;
      elTourBanner.classList.add("show");
      renderModeRadar86(false);
      state.tourIdx++;
    };
    step();
    state.tourTimer = setInterval(step, 5200);
  });

  // Event bindings
  document.getElementById("g-mode-tabs").addEventListener("click", e => {
    const btn = e.target.closest(".mode-btn");
    if (!btn) return;
    stopTour();
    document.querySelectorAll(".mode-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    state.mode = btn.dataset.mode;
    state.searchQuery = "";
    elLeftSearch.value = "";
    renderCurrentMode(false);
  });

  elLeftSearch.addEventListener("input", e => { state.searchQuery = e.target.value; renderCurrentMode(true); });
  elLeftFilters.addEventListener("click", e => {
    const c = e.target.closest(".chip");
    if (!c) return;
    if (c.dataset.filter) { state.catFilter = c.dataset.filter; renderCurrentMode(true); }
    else if (c.dataset.grade) { state.gradeFilter = c.dataset.grade; renderCurrentMode(true); }
  });
  elLeftList.addEventListener("click", e => {
    const it = e.target.closest(".roster-item");
    if (!it) return;
    stopTour();
    if (it.dataset.iata) { state.selectedIata = it.dataset.iata; state.contFilter = "ALL"; renderModeRadar86(false); }
    else if (it.dataset.diffIata) { state.selectedDiffIata = it.dataset.diffIata; renderModeDiff28(false); }
  });
  elRightBody.addEventListener("click", e => {
    const cp = e.target.closest(".cont-pill");
    if (cp) { state.contFilter = cp.dataset.cont; renderModeRadar86(true); return; }
    const dp = e.target.closest(".diff-pill");
    if (dp) { state.diffFilter = dp.dataset.df; renderModeDiff28(true); return; }
    const row = e.target.closest(".city-row");
    if (row && row.dataset.lon && row.dataset.lat) {
      flyTo(parseFloat(row.dataset.lat), parseFloat(row.dataset.lon), 1.4, 900);
    }
  });

  let isNightTex = true;
  document.getElementById("btn-tex").addEventListener("click", function () {
    isNightTex = !isNightTex;
    globe.globeImageUrl(isNightTex ? window.EARTH_NIGHT_URL : window.EARTH_BLUE_URL);
    this.textContent = isNightTex ? "🌃 夜景" : "🌍 蓝星";
  });

  document.getElementById("btn-lbl").addEventListener("click", function () {
    state.showLabels = !state.showLabels;
    this.classList.toggle("active", state.showLabels);
    this.textContent = state.showLabels ? "🏷️ 标注:开" : "🏷️ 标注:关";
    renderCurrentMode(true);
  });

  document.getElementById("btn-spin").addEventListener("click", function () {
    state.autoRotate = !state.autoRotate;
    controls.autoRotate = state.autoRotate;
    this.classList.toggle("active", state.autoRotate);
    this.textContent = state.autoRotate ? "自转:开" : "自转:关";
  });
  document.getElementById("btn-cam-cn").addEventListener("click", () => flyTo(28, 108, 1.85, 900));
  document.getElementById("btn-cam-pac").addEventListener("click", () => flyTo(34, 175, 2.2, 950));
  document.getElementById("btn-cam-eu").addEventListener("click", () => flyTo(48, 65, 1.85, 950));
  document.getElementById("btn-zen").addEventListener("click", function () {
    document.body.classList.toggle("zen-mode");
    this.classList.toggle("active", document.body.classList.contains("zen-mode"));
    this.textContent = document.body.classList.contains("zen-mode") ? "显示" : "全屏";
  });

  window.addEventListener("resize", () => {
    globe.width(window.innerWidth).height(window.innerHeight);
  });

  document.getElementById("btn-lang-toggle").addEventListener("click", function () {
    LANG = isEn() ? "zh" : "en";
    localStorage.setItem("aviation_lang", LANG);
    syncChromeLang();
    renderCurrentMode(true);
  });

  // Launch (supports #global_eu, #pk, #diff28 and ?lang=en|zh)
  syncChromeLang();
  const h = (window.location.hash || "").replace("#", "");
  if (["radar86", "diff28", "pk", "global_eu"].includes(h)) {
    state.mode = h;
    document.querySelectorAll(".mode-btn").forEach(b => b.classList.toggle("active", b.dataset.mode === h));
  }
  renderCurrentMode(false);
})();
