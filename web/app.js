/* Riyadh Intel Desk — Zero-dependency bilingual (EN / AR RTL) web platform client */
(() => {
  "use strict";

  const DATA_ROOT = "./data";
  const STORAGE_THEME = "riyadh_intel_theme_v1";
  const STORAGE_PINS = "riyadh_intel_pins_v1";
  const STORAGE_LANG = "riyadh_intel_lang_v1";

  const I18N = {
    en: {
      pageTitle: "News — Saudi, GCC & Global Markets Briefing",
      brandName: "News",
      brandSub: "Saudi · GCC · Global Markets",
      langToggle: "العربية",
      savedBtn: "Saved",
      copyBtn: "Copy",
      searchPlaceholder: "Search alerts, markets, wire ( / )",
      navAudio: "Voice Summary",
      audioKicker: "VOICE SUMMARY · MAX 3 MIN",
      audioTranscriptBtn: "Transcript",
      audioHideTranscript: "Hide Script",
      audioIdleCaption: "Press Play to listen to a concise 3-minute voice summary of today's briefing.",
      audioPausedCaption: "Paused — tap Play to resume.",
      audioDoneCaption: "Audio summary finished. Tap Play to listen again.",
      audioUnsupported: "Voice playback is not supported in this browser.",
      audioAutoVoice: "Auto Voice",
      navOverview: "Overview & Risk",
      navAlerts: "Top 5 Alerts",
      navArticles: "Deep Dives",
      navMarkets: "Markets & Trends",
      navTakeaways: "Analyst Risks & Catalysts",
      navWire: "Live Wire",
      whatChangedTitle: "What Changed Since Last Briefing",
      saudiPulseTitle: "Saudi Arabia & GCC Strategic Pulse",
      pulseOil: "Oil & Fiscal Signal",
      pulseSar: "SAR & SAMA Liquidity",
      pulseTadawul: "Tadawul Flow Bias",
      riskRadarKicker: "AI RISK RADAR",
      riskComposite: "COMPOSITE RISK",
      alertsKicker: "PRIORITY DISPATCH",
      alertsTitle: "Top 5 Urgent News Alerts",
      filterAll: "All",
      filterCritical: "Critical",
      filterHigh: "High",
      filterElevated: "Elevated",
      articlesKicker: "IN-DEPTH ANALYSIS",
      articlesTitle: "Regional & Global Briefing Articles",
      viewSplit: "Side by Side",
      viewRegional: "Article 1: Saudi/GCC/ME",
      viewGlobal: "Article 2: Global",
      marketsKicker: "CROSS-ASSET DESK",
      marketsTitle: "Market Outlook & Multi-Run Trend Tracker",
      filterAllMarkets: "All (6)",
      dirBullish: "Bullish",
      dirNeutral: "Neutral",
      dirBearish: "Bearish",
      trendSubLabel: "Rolling Snapshot Trajectory",
      takeawaysKicker: "SECOND-ORDER SYNTHESIS",
      takeawaysTitle: "Independent Analyst Takeaways & Hidden Risks",
      catalystsKicker: "LOOKAHEAD · 24–72H",
      catalystsTitle: "Upcoming Catalyst Calendar",
      archiveTitle: "Recent Briefing Archive",
      wireKicker: "LIVE SOURCES",
      wireTitle: "Live News Wire Explorer",
      wireRegional: "Saudi / GCC / ME",
      wireGlobal: "Global Wire",
      footerSchedule: "Schedule: 08:00 · 14:00 · 20:00 Asia/Riyadh (AST) · Zero-Dependency Python 3.12 Automation",
      shortcutSearch: "Search",
      shortcutTheme: "Theme",
      shortcutClear: "Clear",
      drawerKicker: "PERSONAL BRIEF",
      drawerTitle: "Saved Items",
      drawerCopy: "Copy Saved Notes",
      drawerClear: "Clear All",
      latestEdition: "Latest Edition",
      saveAction: "Save",
      savedAction: "Saved",
      removeAction: "Remove",
      strategicImpact: "Strategic Impact:",
      sourceLabel: "Source:",
      sourcesLabel: "Sources:",
      keyDevs: "Key Developments",
      minRead: "min read",
      convictionLabel: "Conviction:",
      driverLabel: "Main driver:",
      levelsLabel: "Key levels:",
      watchLabel: "Watch next:",
      analystNote: "Analyst Note",
      hiddenRisk: "Hidden Risk:",
      openSource: "Open source",
      engineLabel: "Synthesis Engine:",
      editionIdLabel: "Edition ID:",
      groundingLabel: "Verified Grounding Sources:",
      emptyAlerts: "No alerts match the current filter or search query.",
      emptyMarkets: "No market outlooks match the current filter.",
      emptyTakeaways: "No analyst takeaways in this edition.",
      emptyCatalysts: "No scheduled catalysts listed for this edition.",
      emptyArchive: "Archive builds automatically across scheduled runs.",
      emptyWire: "No raw wire headlines match your search.",
      emptyPins: "Click <strong>Save</strong> on any urgent alert or analyst takeaway to pin it here.",
      toastSaved: "Saved to your personal brief",
      toastRemoved: "Removed from saved items",
      toastCopiedBrief: "Copied Markdown briefing to clipboard",
      toastCopiedSaved: "Copied saved items",
      toastCleared: "Cleared saved items",
      toastClipboardErr: "Clipboard unavailable in this browser context",
      nextPrefix: "Next",
      astSuffix: "AST",
      urgencyMap: { CRITICAL: "CRITICAL", HIGH: "HIGH", ELEVATED: "ELEVATED" },
      directionMap: { Bullish: "Bullish", Bearish: "Bearish", Neutral: "Neutral" },
      levelMap: { High: "High", Medium: "Medium", Low: "Low", Moderate: "Moderate", Elevated: "Elevated" },
      catMap: {
        USD: "USD",
        "Global Stocks": "Global Stocks",
        "Saudi Stocks": "Saudi Stocks",
        Crypto: "Crypto",
        Gold: "Gold",
        Oil: "Oil",
      },
      article1Kicker: "ARTICLE 1 · SAUDI ARABIA, GCC & MIDDLE EAST",
      article2Kicker: "ARTICLE 2 · GLOBAL POLITICS & MACROECONOMY",
      noArNotice: "Arabic translation is not available for this older archived edition; showing English.",
    },
    ar: {
      pageTitle: "الأخبار — نشرة السعودية والخليج والأسواق العالمية",
      brandName: "الأخبار",
      brandSub: "السعودية · الخليج · الأسواق العالمية",
      langToggle: "EN",
      savedBtn: "المحفوظات",
      copyBtn: "نسخ",
      searchPlaceholder: "ابحث في التنبيهات والأسواق والأخبار ( / )",
      navAudio: "الموجز الصوتي",
      audioKicker: "موجز صوتي · ٣ دقائق كحد أقصى",
      audioTranscriptBtn: "النص المقروء",
      audioHideTranscript: "إخفاء النص",
      audioIdleCaption: "اضغط تشغيل للاستماع إلى ملخص صوتي موجز لأهم أخبار اليوم خلال 3 دقائق.",
      audioPausedCaption: "متوقف مؤقتاً — اضغط تشغيل للمتابعة.",
      audioDoneCaption: "انتهى الموجز الصوتي. اضغط تشغيل لإعادة الاستماع.",
      audioUnsupported: "التشغيل الصوتي غير مدعوم في هذا المتصفح.",
      audioAutoVoice: "صوت تلقائي",
      navOverview: "الملخص والمخاطر",
      navAlerts: "أهم 5 تنبيهات",
      navArticles: "التحليلات المعمقة",
      navMarkets: "الأسواق والاتجاهات",
      navTakeaways: "رؤى المحللين والمحفزات",
      navWire: "شريط الأخبار المباشر",
      whatChangedTitle: "ما الذي تغيّر منذ النشرة السابقة",
      saudiPulseTitle: "نبض السعودية والخليج الاستراتيجي",
      pulseOil: "إشارة النفط والمالية العامة",
      pulseSar: "الريال وسيولة ساما",
      pulseTadawul: "توجه تدفقات تداول",
      riskRadarKicker: "رادار المخاطر بالذكاء الاصطناعي",
      riskComposite: "مؤشر المخاطر",
      alertsKicker: "إشعارات عاجلة",
      alertsTitle: "أهم 5 تنبيهات إخبارية عاجلة",
      filterAll: "الكل",
      filterCritical: "حرج",
      filterHigh: "مرتفع",
      filterElevated: "متصاعد",
      articlesKicker: "تحليل معمّق",
      articlesTitle: "التقارير السياسية والاقتصادية الإقليمية والعالمية",
      viewSplit: "عرض مزدوج",
      viewRegional: "التقرير 1: السعودية والخليج",
      viewGlobal: "التقرير 2: الشأن العالمي",
      marketsKicker: "مكتب الأصول المتعددة",
      marketsTitle: "توقعات الأسواق ومتتبع المسار التاريخي",
      filterAllMarkets: "الكل (6)",
      dirBullish: "صاعد",
      dirNeutral: "محايد",
      dirBearish: "هابط",
      trendSubLabel: "المسار التاريخي عبر النشرات",
      takeawaysKicker: "قراءة تحليلية مستقلة",
      takeawaysTitle: "استنتاجات المحللين والمخاطر الخفية",
      catalystsKicker: "الأجندة القادمة · 24–72 ساعة",
      catalystsTitle: "تقويم المحفزات المرتقبة",
      archiveTitle: "أرشيف النشرات السابقة",
      wireKicker: "مصادر الأخبار الحية",
      wireTitle: "مستكشف شريط الأخبار المباشر",
      wireRegional: "السعودية والخليج والشرق الأوسط",
      wireGlobal: "الأخبار العالمية",
      footerSchedule: "جدول التحديث: 08:00 · 14:00 · 20:00 بتوقيت الرياض · أتمتة Python 3.12 بدون اعتماديات",
      shortcutSearch: "بحث",
      shortcutTheme: "المظهر",
      shortcutClear: "إغلاق",
      drawerKicker: "موجزك الشخصي",
      drawerTitle: "العناصر المحفوظة",
      drawerCopy: "نسخ المحفوظات",
      drawerClear: "مسح الكل",
      latestEdition: "أحدث نشرة",
      saveAction: "حفظ",
      savedAction: "محفوظ",
      removeAction: "حذف",
      strategicImpact: "الأثر الاستراتيجي:",
      sourceLabel: "المصدر:",
      sourcesLabel: "المصادر:",
      keyDevs: "أبرز التطورات",
      minRead: "دقائق قراءة",
      convictionLabel: "درجة القناعة:",
      driverLabel: "المحرك الرئيسي:",
      levelsLabel: "المستويات المحورية:",
      watchLabel: "ما يجب مراقبته:",
      analystNote: "ملاحظة تحليلية",
      hiddenRisk: "الخطر الخفي:",
      openSource: "فتح المصدر",
      engineLabel: "محرك التحليل:",
      editionIdLabel: "رمز النشرة:",
      groundingLabel: "مصادر التحقق الموثقة:",
      emptyAlerts: "لا توجد تنبيهات مطابقة للتصفية أو البحث الحالي.",
      emptyMarkets: "لا توجد توقعات أسواق مطابقة للتصفية الحالية.",
      emptyTakeaways: "لا توجد استنتاجات تحليلية في هذه النشرة.",
      emptyCatalysts: "لا توجد محفزات مجدولة في هذه النشرة.",
      emptyArchive: "يتراكم الأرشيف تلقائياً مع كل نشرة مجدولة.",
      emptyWire: "لا توجد عناوين أخبار مطابقة لبحثك.",
      emptyPins: "اضغط على <strong>حفظ</strong> في أي تنبيه عاجل أو ملاحظة تحليلية لتثبيتها هنا.",
      toastSaved: "تم الحفظ في موجزك الشخصي",
      toastRemoved: "تمت الإزالة من المحفوظات",
      toastCopiedBrief: "تم نسخ النشرة بصيغة Markdown",
      toastCopiedSaved: "تم نسخ العناصر المحفوظة",
      toastCleared: "تم مسح جميع المحفوظات",
      toastClipboardErr: "الحافظة غير متاحة في هذا المتصفح",
      nextPrefix: "القادمة",
      astSuffix: "توقيت الرياض",
      urgencyMap: { CRITICAL: "حرج", HIGH: "مرتفع", ELEVATED: "متصاعد" },
      directionMap: { Bullish: "صاعد", Bearish: "هابط", Neutral: "محايد" },
      levelMap: { High: "مرتفع", Medium: "متوسط", Low: "منخفض", Moderate: "متوسط", Elevated: "مرتفع" },
      catMap: {
        USD: "الدولار الأمريكي",
        "Global Stocks": "الأسهم العالمية",
        "Saudi Stocks": "الأسهم السعودية",
        Crypto: "العملات الرقمية",
        Gold: "الذهب",
        Oil: "النفط",
      },
      article1Kicker: "التقرير 1 · السعودية والخليج والشرق الأوسط",
      article2Kicker: "التقرير 2 · السياسة والاقتصاد العالمي",
      noArNotice: "الترجمة العربية غير متوفرة لهذه النشرة المؤرشفة القديمة؛ يتم عرض النسخة الإنجليزية.",
    },
  };

  const state = {
    lang: "en",
    report: null,
    index: null,
    series: null,
    selectedEditionId: "latest",
    alertFilter: "ALL",
    articleView: "split",
    marketFilter: "ALL",
    wireTab: "regional",
    searchQuery: "",
    selectedTrendSymbol: null,
    pins: loadPins(),
  };

  const $ = (id) => document.getElementById(id);
  const t = (key) => (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;

  function activeReport() {
    const base = state.report;
    if (!base) return null;
    if (state.lang === "ar" && base.ar && typeof base.ar === "object") {
      return {
        ...base,
        ...base.ar,
        edition_id: base.edition_id,
        generated_at_riyadh: base.generated_at_riyadh,
        generated_at_utc: base.generated_at_utc,
        provider_used: base.provider_used,
        grounding_sources: base.grounding_sources,
        raw_market_quotes: base.raw_market_quotes,
        raw_regional_news: base.raw_regional_news,
        raw_global_news: base.raw_global_news,
      };
    }
    return base;
  }

  function escapeHtml(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function safeUrl(url) {
    if (!url || typeof url !== "string") return "";
    const trimmed = url.trim();
    if (/^https?:\/\//i.test(trimmed)) return trimmed;
    return "";
  }

  function loadPins() {
    try {
      const parsed = JSON.parse(localStorage.getItem(STORAGE_PINS) || "[]");
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function savePins() {
    try {
      localStorage.setItem(STORAGE_PINS, JSON.stringify(state.pins));
    } catch {
      // Ignore storage quota issues.
    }
    renderPinsUI();
  }

  function isPinned(key) {
    return state.pins.some((item) => item.key === key);
  }

  function togglePin(entry) {
    if (isPinned(entry.key)) {
      state.pins = state.pins.filter((item) => item.key !== entry.key);
      showToast(t("toastRemoved"));
    } else {
      state.pins = [entry, ...state.pins].slice(0, 50);
      showToast(t("toastSaved"));
    }
    savePins();
    renderAlerts();
    renderTakeaways();
  }

  let toastTimer = null;
  function showToast(message) {
    const el = $("toast");
    if (!el) return;
    el.textContent = message;
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      el.hidden = true;
    }, 2400);
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem(STORAGE_THEME, theme);
    } catch {
      // Ignore storage errors.
    }
    const moon = $("theme-icon-moon");
    const sun = $("theme-icon-sun");
    if (moon && sun) {
      moon.hidden = theme === "dark";
      sun.hidden = theme !== "dark";
    }
  }

  function initTheme() {
    let preferred = "light";
    try {
      preferred = localStorage.getItem(STORAGE_THEME) || "light";
    } catch {
      preferred = "light";
    }
    applyTheme(preferred === "dark" ? "dark" : "light");
  }

  function applyLanguage(lang) {
    state.lang = lang === "ar" ? "ar" : "en";
    document.documentElement.lang = state.lang;
    document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
    document.title = t("pageTitle");

    try {
      localStorage.setItem(STORAGE_LANG, state.lang);
    } catch {
      // Ignore storage errors.
    }

    const langBtn = $("lang-toggle");
    if (langBtn) langBtn.textContent = t("langToggle");

    const searchInput = $("global-search");
    if (searchInput) searchInput.placeholder = t("searchPlaceholder");

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (key) el.textContent = t(key);
    });

    updateRiyadhClock();
    if (state.report) {
      if (state.lang === "ar" && !state.report.ar) {
        showBanner(t("noArNotice"));
      } else {
        showBanner("");
      }
      renderAll();
    }
  }

  function initLanguage() {
    const params = new URLSearchParams(window.location.search);
    const paramLang = (params.get("lang") || "").toLowerCase();
    if (paramLang === "ar" || paramLang === "en") {
      applyLanguage(paramLang);
      return;
    }
    let saved = "en";
    try {
      saved = localStorage.getItem(STORAGE_LANG) || "en";
    } catch {
      saved = "en";
    }
    applyLanguage(saved === "ar" ? "ar" : "en");
  }

  /* Live Riyadh Clock & Next Scheduled Edition Countdown (08:00, 14:00, 20:00 AST) */
  function updateRiyadhClock() {
    const now = new Date();
    const astFormatter = new Intl.DateTimeFormat("en-GB", {
      timeZone: "Asia/Riyadh",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hour12: false,
    });
    const clockEl = $("riyadh-clock");
    if (clockEl) {
      clockEl.textContent = `${astFormatter.format(now)} ${t("astSuffix")}`;
    }

    const astMs = now.getTime() + 3 * 3600 * 1000;
    const astDate = new Date(astMs);
    const curMinutes = astDate.getUTCHours() * 60 + astDate.getUTCMinutes();
    const scheduleHours = [8, 14, 20];
    let nextMins = null;
    let nextLabel = "08:00";

    for (const h of scheduleHours) {
      if (h * 60 > curMinutes) {
        nextMins = h * 60 - curMinutes;
        nextLabel = `${String(h).padStart(2, "0")}:00`;
        break;
      }
    }
    if (nextMins === null) {
      nextMins = 24 * 60 - curMinutes + 8 * 60;
      nextLabel = "08:00";
    }
    const hrs = Math.floor(nextMins / 60);
    const mins = nextMins % 60;
    const cdEl = $("next-run-countdown");
    if (cdEl) {
      cdEl.textContent = `${t("nextPrefix")} (${nextLabel}): ${hrs}h ${String(mins).padStart(2, "0")}m`;
    }
  }

  async function fetchJson(path) {
    const sep = path.includes("?") ? "&" : "?";
    const res = await fetch(`${path}${sep}t=${Date.now()}`, { cache: "no-store" });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status} fetching ${path}`);
    }
    return res.json();
  }

  function showBanner(msg) {
    const el = $("status-banner");
    if (!el) return;
    if (!msg) {
      el.hidden = true;
      el.textContent = "";
      return;
    }
    el.textContent = msg;
    el.hidden = false;
  }

  function formatPrice(val) {
    if (typeof val !== "number" || Number.isNaN(val)) return "--";
    if (val >= 10) {
      return val.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }
    return val.toLocaleString("en-US", { minimumFractionDigits: 4, maximumFractionDigits: 4 });
  }

  function formatPct(val) {
    if (typeof val !== "number" || Number.isNaN(val)) return "—";
    const sign = val >= 0 ? "+" : "";
    return `${sign}${val.toFixed(2)}%`;
  }

  function pctClass(val) {
    if (typeof val !== "number" || Number.isNaN(val)) return "pct-flat";
    if (val > 0.005) return "pct-pos";
    if (val < -0.005) return "pct-neg";
    return "pct-flat";
  }

  function riskColor(score) {
    if (score >= 75) return "#b91c1c";
    if (score >= 55) return "#b45309";
    if (score >= 35) return "#2563eb";
    return "#15803d";
  }

  function matchesSearch(text) {
    const q = state.searchQuery.trim().toLowerCase();
    if (!q) return true;
    return String(text || "").toLowerCase().includes(q);
  }

  function labelCategory(cat) {
    return t("catMap")[cat] || cat;
  }

  function labelUrgency(u) {
    const key = String(u || "ELEVATED").toUpperCase();
    return t("urgencyMap")[key] || key;
  }

  function labelDirection(d) {
    return t("directionMap")[d] || d;
  }

  function labelLevel(l) {
    return t("levelMap")[l] || l;
  }

  /* Renderers */
  function renderTickerStrip() {
    const container = $("market-ticker-strip");
    const r = activeReport();
    if (!container || !r) return;
    const quotes = Array.isArray(r.raw_market_quotes) ? r.raw_market_quotes : [];

    const picked = [];
    const seen = new Set();
    for (const q of quotes) {
      if (!seen.has(q.category)) {
        seen.add(q.category);
        picked.push(q);
      }
    }

    if (!picked.length) {
      container.innerHTML = `<div class="skeleton-line">--</div>`;
      return;
    }

    container.innerHTML = picked
      .slice(0, 6)
      .map(
        (q) => `
      <button type="button" class="ticker-item" data-jump-symbol="${escapeHtml(q.symbol)}">
        <span class="ticker-cat">${escapeHtml(labelCategory(q.category))}</span>
        <span class="ticker-name">${escapeHtml(q.name)}</span>
        <span class="ticker-val-row">
          <span class="ticker-price">${escapeHtml(formatPrice(q.price))}</span>
          <span class="ticker-pct ${pctClass(q.change_pct)}">${escapeHtml(formatPct(q.change_pct))}</span>
        </span>
      </button>`
      )
      .join("");

    container.querySelectorAll("[data-jump-symbol]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const sym = btn.getAttribute("data-jump-symbol");
        if (sym) {
          state.selectedTrendSymbol = sym;
          renderTrendPanel();
          $("markets")?.scrollIntoView({ behavior: "smooth" });
        }
      });
    });
  }

  function renderHeroAndRisk() {
    const r = activeReport();
    if (!r) return;

    const editionName = r.edition || "Briefing";
    $("edition-kicker").textContent =
      state.lang === "ar"
        ? `${editionName} · توقيت الرياض`
        : `${editionName.toUpperCase()} · ASIA/RIYADH`;
    $("edition-timestamps").textContent = `${r.generated_at_riyadh || ""} | ${r.generated_at_utc || ""}`;
    $("edition-title").textContent = editionName;
    $("executive-summary").textContent = r.executive_summary || "";

    const deltaPanel = $("what-changed-panel");
    const deltaList = $("what-changed-list");
    const changes = Array.isArray(r.what_changed) ? r.what_changed.filter(Boolean) : [];
    if (changes.length && deltaPanel && deltaList) {
      deltaPanel.hidden = false;
      deltaList.innerHTML = changes.map((c) => `<li>${escapeHtml(c)}</li>`).join("");
    } else if (deltaPanel) {
      deltaPanel.hidden = true;
    }

    const pulsePanel = $("saudi-pulse-panel");
    const pulseGrid = $("saudi-pulse-grid");
    const pulseNote = $("saudi-pulse-note");
    const pulse = r.saudi_gcc_pulse;
    if (pulse && pulsePanel && pulseGrid) {
      pulsePanel.hidden = false;
      const tiles = [
        { title: t("pulseOil"), body: pulse.oil_fiscal_signal },
        { title: t("pulseSar"), body: pulse.sar_liquidity_tone },
        { title: t("pulseTadawul"), body: pulse.tadawul_flow_bias },
      ];
      pulseGrid.innerHTML = tiles
        .map(
          (tile) => `
        <div class="pulse-tile">
          <div class="pulse-tile-title">${escapeHtml(tile.title)}</div>
          <div class="pulse-tile-body">${escapeHtml(tile.body || "—")}</div>
        </div>`
        )
        .join("");
      pulseNote.textContent = pulse.strategic_note || "";
      pulseNote.hidden = !pulse.strategic_note;
    } else if (pulsePanel) {
      pulsePanel.hidden = true;
    }

    const radar = r.risk_radar;
    const score = radar && typeof radar.overall_score === "number" ? radar.overall_score : 50;
    const color = riskColor(score);
    $("risk-regime-label").textContent = radar?.regime_label || "Macro Watch";
    $("risk-score-badge").textContent = `${score} / 100`;
    $("risk-summary").textContent = radar?.summary || "";

    const radius = 64;
    const circumference = Math.PI * radius;
    const dashOffset = circumference * (1 - Math.max(0, Math.min(100, score)) / 100);
    $("risk-gauge-wrap").innerHTML = `
      <svg width="176" height="104" viewBox="0 0 176 104" role="img" aria-label="Risk score ${score} out of 100">
        <path d="M 24 86 A 64 64 0 0 1 152 86" fill="none" stroke="var(--bg-inset)" stroke-width="12" stroke-linecap="round"/>
        <path d="M 24 86 A 64 64 0 0 1 152 86" fill="none" stroke="${color}" stroke-width="12" stroke-linecap="round"
          stroke-dasharray="${circumference.toFixed(1)}" stroke-dashoffset="${dashOffset.toFixed(1)}"/>
        <text x="88" y="72" text-anchor="middle" fill="var(--ink-primary)" font-family="var(--font-mono)" font-size="28" font-weight="700">${score}</text>
        <text x="88" y="92" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font-sans)" font-size="10.5" font-weight="700">${escapeHtml(t("riskComposite"))}</text>
      </svg>`;

    const dims = Array.isArray(radar?.dimensions) ? radar.dimensions : [];
    $("risk-dimensions").innerHTML = dims
      .map((d) => {
        const dScore = typeof d.score === "number" ? d.score : 50;
        const dColor = riskColor(dScore);
        return `
        <div class="risk-dim-row">
          <div class="risk-dim-top">
            <span class="risk-dim-label">${escapeHtml(d.label)}</span>
            <span class="risk-dim-val">${dScore} · ${escapeHtml(labelLevel(d.status || ""))}</span>
          </div>
          <div class="risk-bar-track">
            <div class="risk-bar-fill" style="width:${dScore}%;background-color:${dColor};"></div>
          </div>
          <div class="risk-dim-note">${escapeHtml(d.rationale || "")}</div>
        </div>`;
      })
      .join("");
  }

  function renderAlerts() {
    const container = $("urgent-alerts-container");
    const r = activeReport();
    if (!container || !r) return;
    const allAlerts = Array.isArray(r.urgent_alerts) ? r.urgent_alerts : [];

    const filtered = allAlerts.filter((a) => {
      if (state.alertFilter !== "ALL" && String(a.urgency).toUpperCase() !== state.alertFilter) {
        return false;
      }
      return matchesSearch(`${a.headline} ${a.summary} ${a.impact} ${a.source_name}`);
    });

    if (!filtered.length) {
      container.innerHTML = `<div class="sheet empty-state">${escapeHtml(t("emptyAlerts"))}</div>`;
      return;
    }

    container.innerHTML = filtered
      .map((a) => {
        const pinKey = `alert:${r.edition_id}:${a.rank}`;
        const pinned = isPinned(pinKey);
        const href = safeUrl(a.source_url);
        const srcHtml = href
          ? `<a class="source-link" href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(a.source_name || "Source")} &nearr;</a>`
          : `<span>${escapeHtml(a.source_name || "Wire")}</span>`;
        const urgency = String(a.urgency || "ELEVATED").toUpperCase();
        return `
        <article class="alert-card">
          <div class="alert-rank-col">
            <span class="alert-rank">#${escapeHtml(a.rank)}</span>
          </div>
          <div>
            <div class="alert-top-row">
              <div class="alert-badges">
                <span class="urgency-tag urgency-${escapeHtml(urgency)}">${escapeHtml(labelUrgency(urgency))}</span>
              </div>
              <button type="button" class="pin-btn ${pinned ? "pinned" : ""}" data-pin-alert="${escapeHtml(a.rank)}">
                ${escapeHtml(pinned ? t("savedAction") : t("saveAction"))}
              </button>
            </div>
            <h3 class="alert-headline">${escapeHtml(a.headline)}</h3>
            <p class="alert-summary">${escapeHtml(a.summary)}</p>
            ${a.impact ? `<div class="alert-impact"><strong>${escapeHtml(t("strategicImpact"))}</strong> ${escapeHtml(a.impact)}</div>` : ""}
            <div class="alert-source">${escapeHtml(t("sourceLabel"))} ${srcHtml}</div>
          </div>
        </article>`;
      })
      .join("");

    container.querySelectorAll("[data-pin-alert]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const rank = Number(btn.getAttribute("data-pin-alert"));
        const alert = allAlerts.find((item) => item.rank === rank);
        if (!alert) return;
        togglePin({
          key: `alert:${r.edition_id}:${alert.rank}`,
          type: `#${alert.rank} (${labelUrgency(alert.urgency)})`,
          title: alert.headline,
          body: `${alert.summary} ${alert.impact ? t("strategicImpact") + " " + alert.impact : ""}`.trim(),
          edition: r.generated_at_riyadh,
          url: safeUrl(alert.source_url),
        });
      });
    });
  }

  function estimateReadMins(article) {
    const words = (article?.paragraphs || []).join(" ").trim().split(/\s+/).filter(Boolean).length;
    return Math.max(1, Math.round(words / 160));
  }

  function renderArticleCard(article, kickerLabel) {
    if (!article) return "";
    const readMins = estimateReadMins(article);
    const paragraphs = (article.paragraphs || [])
      .map((p) => `<p>${escapeHtml(p)}</p>`)
      .join("");
    const points = Array.isArray(article.key_points) && article.key_points.length
      ? `<div class="key-points-box">
          <div class="sub-label">${escapeHtml(t("keyDevs"))}</div>
          <ul>${article.key_points.map((pt) => `<li>${escapeHtml(pt)}</li>`).join("")}</ul>
        </div>`
      : "";
    const sources = Array.isArray(article.sources) && article.sources.length
      ? `<div class="article-sources">
          <span>${escapeHtml(t("sourcesLabel"))}</span>
          ${article.sources
            .map((s) => {
              const href = safeUrl(s.url);
              return href
                ? `<a class="source-link" href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(s.name || "Source")}</a>`
                : `<span>${escapeHtml(s.name || "Wire")}</span>`;
            })
            .join(" · ")}
        </div>`
      : "";

    return `
      <article class="sheet article-sheet">
        <div class="article-meta-row">
          <span class="kicker">${escapeHtml(kickerLabel || article.section_label || "")}</span>
          <span class="mono-meta">${readMins} ${escapeHtml(t("minRead"))}</span>
        </div>
        <h3 class="article-headline">${escapeHtml(article.headline)}</h3>
        ${article.subheadline ? `<p class="article-sub">${escapeHtml(article.subheadline)}</p>` : ""}
        <div class="article-body">${paragraphs}</div>
        ${points}
        ${sources}
      </article>`;
  }

  function renderArticles() {
    const container = $("articles-container");
    const r = activeReport();
    if (!container || !r) return;

    container.classList.toggle("single-col", state.articleView !== "split");

    const parts = [];
    if (state.articleView === "split" || state.articleView === "regional") {
      parts.push(renderArticleCard(r.regional_article, t("article1Kicker")));
    }
    if (state.articleView === "split" || state.articleView === "global") {
      parts.push(renderArticleCard(r.global_article, t("article2Kicker")));
    }
    container.innerHTML = parts.join("");
  }

  /* Interactive SVG Market Trend Visualizer */
  function renderTrendPanel() {
    const chipsEl = $("trend-symbol-chips");
    const chartBox = $("trend-chart-box");
    const nameEl = $("trend-symbol-name");
    const priceEl = $("trend-latest-price");
    const deltaEl = $("trend-delta-pill");
    const footEl = $("trend-footnote");

    if (!chipsEl || !chartBox) return;

    const symbolsObj = state.series?.symbols || {};
    const symbolKeys = Object.keys(symbolsObj);

    if (!symbolKeys.length) {
      nameEl.textContent = "--";
      priceEl.textContent = "";
      deltaEl.textContent = "";
      chipsEl.innerHTML = "";
      chartBox.innerHTML = `<div class="empty-state">${escapeHtml(t("emptyArchive"))}</div>`;
      footEl.textContent = "";
      return;
    }

    if (!state.selectedTrendSymbol || !symbolsObj[state.selectedTrendSymbol]) {
      const preferredOrder = ["BZ=F", "KSA", "^GSPC", "DXY", "GC=F", "BTC-USD"];
      state.selectedTrendSymbol =
        preferredOrder.find((s) => symbolsObj[s]) || symbolKeys[0];
    }

    chipsEl.innerHTML = symbolKeys
      .map((sym) => {
        const active = sym === state.selectedTrendSymbol ? "active" : "";
        return `<button type="button" class="trend-chip ${active}" data-trend-sym="${escapeHtml(sym)}">${escapeHtml(sym)}</button>`;
      })
      .join("");

    chipsEl.querySelectorAll("[data-trend-sym]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedTrendSymbol = btn.getAttribute("data-trend-sym");
        renderTrendPanel();
      });
    });

    const entry = symbolsObj[state.selectedTrendSymbol];
    const points = Array.isArray(entry.points) ? entry.points : [];
    const latest = points[points.length - 1];
    const first = points[0];

    nameEl.textContent = `${entry.name} (${entry.symbol})`;
    priceEl.textContent = latest ? `${formatPrice(latest.price)} ${entry.currency || ""}` : "--";

    let seriesChangePct = latest?.change_pct ?? null;
    let deltaBasis = "1D/24h";
    if (points.length >= 2 && first?.price > 0 && latest?.price > 0) {
      seriesChangePct = ((latest.price - first.price) / first.price) * 100;
      deltaBasis = state.lang === "ar" ? `${points.length} نشرات` : `${points.length} runs`;
    }

    deltaEl.textContent =
      seriesChangePct !== null
        ? `${formatPct(seriesChangePct)} (${deltaBasis})`
        : state.lang === "ar"
          ? "نقطة أساس حية"
          : "Live baseline";
    deltaEl.className = `trend-delta-pill ${
      seriesChangePct > 0.005 ? "dir-Bullish" : seriesChangePct < -0.005 ? "dir-Bearish" : "dir-Neutral"
    }`;

    const width = 760;
    const height = 175;
    const padX = 42;
    const padY = 20;

    if (points.length === 1) {
      const p = points[0];
      const msg =
        state.lang === "ar"
          ? `تم تسجيل نقطة الأساس (${p.riyadh}) — يُرسم خط الاتجاه تلقائياً بعد نشرتين`
          : `Baseline captured (${p.riyadh}) — trend line plots automatically after 2+ editions`;
      chartBox.innerHTML = `
        <svg class="trend-svg" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none">
          <line x1="${padX}" y1="${height / 2}" x2="${width - padX}" y2="${height / 2}" stroke="var(--border-strong)" stroke-dasharray="4 4" stroke-width="1.5"/>
          <circle cx="${width / 2}" cy="${height / 2}" r="6" fill="var(--accent-editorial)"/>
          <text x="${width / 2}" y="${height / 2 - 14}" text-anchor="middle" fill="var(--ink-primary)" font-family="var(--font-mono)" font-size="13" font-weight="700">${escapeHtml(formatPrice(p.price))} ${escapeHtml(entry.currency || "")}</text>
          <text x="${width / 2}" y="${height / 2 + 24}" text-anchor="middle" fill="var(--ink-muted)" font-family="var(--font-sans)" font-size="12">${escapeHtml(msg)}</text>
        </svg>`;
      footEl.textContent = `${labelCategory(entry.category)} · ${points.length}`;
      return;
    }

    const prices = points.map((p) => p.price);
    const minVal = Math.min(...prices);
    const maxVal = Math.max(...prices);
    const span = maxVal - minVal || Math.max(maxVal * 0.01, 1);

    const coords = points.map((p, idx) => {
      const x = padX + (idx / (points.length - 1)) * (width - padX * 2);
      const y = height - padY - ((p.price - minVal) / span) * (height - padY * 2);
      return { x, y, point: p };
    });

    const linePath = coords.map((c, i) => `${i === 0 ? "M" : "L"} ${c.x.toFixed(1)} ${c.y.toFixed(1)}`).join(" ");
    const areaPath = `${linePath} L ${coords[coords.length - 1].x.toFixed(1)} ${(height - padY).toFixed(1)} L ${coords[0].x.toFixed(1)} ${(height - padY).toFixed(1)} Z`;
    const strokeColor =
      seriesChangePct !== null && seriesChangePct < -0.005 ? "var(--signal-bear-fg)" : "var(--accent-editorial)";

    chartBox.innerHTML = `
      <svg class="trend-svg" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none">
        <defs>
          <linearGradient id="trendGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="${strokeColor}" stop-opacity="0.22"/>
            <stop offset="100%" stop-color="${strokeColor}" stop-opacity="0.01"/>
          </linearGradient>
        </defs>
        <line x1="${padX}" y1="${padY}" x2="${width - padX}" y2="${padY}" stroke="var(--border-hairline)" stroke-width="1"/>
        <line x1="${padX}" y1="${height - padY}" x2="${width - padX}" y2="${height - padY}" stroke="var(--border-hairline)" stroke-width="1"/>
        <path d="${areaPath}" fill="url(#trendGrad)"/>
        <path d="${linePath}" fill="none" stroke="${strokeColor}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>
        ${coords
          .map(
            (c, idx) => `
          <circle class="trend-dot" data-idx="${idx}" cx="${c.x.toFixed(1)}" cy="${c.y.toFixed(1)}" r="4.5" fill="var(--bg-surface)" stroke="${strokeColor}" stroke-width="2.2" style="cursor:pointer;"/>`
          )
          .join("")}
        <text x="${padX}" y="${padY - 5}" fill="var(--ink-muted)" font-family="var(--font-mono)" font-size="10.5">High: ${escapeHtml(formatPrice(maxVal))}</text>
        <text x="${padX}" y="${height - 4}" fill="var(--ink-muted)" font-family="var(--font-mono)" font-size="10.5">Low: ${escapeHtml(formatPrice(minVal))}</text>
      </svg>
      <div class="trend-tooltip" id="trend-tooltip" hidden></div>`;

    const tooltip = $("trend-tooltip");
    chartBox.querySelectorAll(".trend-dot").forEach((dot) => {
      dot.addEventListener("mouseenter", () => {
        const idx = Number(dot.getAttribute("data-idx"));
        const c = coords[idx];
        if (!c || !tooltip) return;
        tooltip.innerHTML = `<strong>${escapeHtml(formatPrice(c.point.price))} ${escapeHtml(entry.currency || "")}</strong><br>${escapeHtml(c.point.riyadh)}`;
        tooltip.style.left = `${(c.x / width) * 100}%`;
        tooltip.style.top = `${(c.y / height) * 100}%`;
        tooltip.hidden = false;
      });
      dot.addEventListener("mouseleave", () => {
        if (tooltip) tooltip.hidden = true;
      });
    });

    footEl.textContent = `${labelCategory(entry.category)} · ${points.length} (${first.riyadh} → ${latest.riyadh})`;
  }

  function renderMarketOutlook() {
    const container = $("market-outlook-container");
    const r = activeReport();
    if (!container || !r) return;

    const items = Array.isArray(r.market_outlook) ? r.market_outlook : [];
    const filtered = items.filter((m) => {
      if (state.marketFilter !== "ALL" && m.direction !== state.marketFilter) return false;
      return matchesSearch(`${m.asset_class} ${m.benchmark} ${m.main_driver} ${m.watch_next} ${m.key_levels || ""}`);
    });

    if (!filtered.length) {
      container.innerHTML = `<div class="sheet empty-state" style="grid-column:1/-1;">${escapeHtml(t("emptyMarkets"))}</div>`;
      return;
    }

    container.innerHTML = filtered
      .map((m) => {
        const conv = (m.conviction || "Medium").toLowerCase();
        const filled = conv.startsWith("hi") ? 3 : conv.startsWith("lo") ? 1 : 2;
        const bars = [1, 2, 3]
          .map((n) => `<span class="conv-bar ${n <= filled ? "filled" : ""}"></span>`)
          .join("");
        return `
        <article class="outlook-card">
          <div class="outlook-head">
            <h3 class="outlook-asset">${escapeHtml(m.asset_class)}</h3>
            <span class="direction-pill dir-${escapeHtml(m.direction)}">${escapeHtml(labelDirection(m.direction))}</span>
          </div>
          <div class="outlook-bench">${escapeHtml(m.benchmark)}</div>
          <div class="conviction-row">
            <span>${escapeHtml(t("convictionLabel"))} <strong>${escapeHtml(labelLevel(m.conviction || "Medium"))}</strong><span class="conviction-bars" aria-hidden="true">${bars}</span></span>
            <span class="mono-meta">${escapeHtml(m.time_horizon || "24-72h")}</span>
          </div>
          <div class="outlook-field"><strong>${escapeHtml(t("driverLabel"))}</strong> ${escapeHtml(m.main_driver)}</div>
          ${m.key_levels ? `<div class="outlook-field"><strong>${escapeHtml(t("levelsLabel"))}</strong> ${escapeHtml(m.key_levels)}</div>` : ""}
          <div class="outlook-field"><strong>${escapeHtml(t("watchLabel"))}</strong> ${escapeHtml(m.watch_next)}</div>
        </article>`;
      })
      .join("");
  }

  function renderTakeaways() {
    const container = $("takeaways-container");
    const r = activeReport();
    if (!container || !r) return;
    const list = Array.isArray(r.analyst_takeaways) ? r.analyst_takeaways : [];
    if (!list.length) {
      container.innerHTML = `<div class="sheet empty-state">${escapeHtml(t("emptyTakeaways"))}</div>`;
      return;
    }

    container.innerHTML = list
      .map((item, idx) => {
        const key = `takeaway:${r.edition_id}:${idx + 1}`;
        const pinned = isPinned(key);
        return `
        <article class="takeaway-card">
          <div class="takeaway-head">
            <span class="takeaway-kicker">${escapeHtml(t("analystNote"))} #${idx + 1}</span>
            <button type="button" class="pin-btn ${pinned ? "pinned" : ""}" data-pin-takeaway="${idx}">
              ${escapeHtml(pinned ? t("savedAction") : t("saveAction"))}
            </button>
          </div>
          <h3 class="takeaway-title">${escapeHtml(item.title)}</h3>
          <p class="takeaway-analysis">${escapeHtml(item.analysis)}</p>
          <div class="takeaway-risk"><strong>${escapeHtml(t("hiddenRisk"))}</strong> ${escapeHtml(item.hidden_risk)}</div>
        </article>`;
      })
      .join("");

    container.querySelectorAll("[data-pin-takeaway]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.getAttribute("data-pin-takeaway"));
        const item = list[idx];
        if (!item) return;
        togglePin({
          key: `takeaway:${r.edition_id}:${idx + 1}`,
          type: `${t("analystNote")} #${idx + 1}`,
          title: item.title,
          body: `${item.analysis} ${t("hiddenRisk")} ${item.hidden_risk}`,
          edition: r.generated_at_riyadh,
          url: "",
        });
      });
    });
  }

  function renderCatalystsAndArchive() {
    const catEl = $("catalysts-container");
    const r = activeReport();
    const catalysts = Array.isArray(r?.upcoming_catalysts) ? r.upcoming_catalysts : [];

    if (catEl) {
      if (!catalysts.length) {
        catEl.innerHTML = `<div class="empty-state">${escapeHtml(t("emptyCatalysts"))}</div>`;
      } else {
        catEl.innerHTML = catalysts
          .map(
            (c) => `
          <div class="catalyst-row">
            <div class="catalyst-time">${escapeHtml(c.timing)}</div>
            <div>
              <div class="catalyst-event">${escapeHtml(c.event)}</div>
              <div class="catalyst-focus">${escapeHtml(c.focus)}</div>
            </div>
            <span class="impact-tag impact-${escapeHtml(c.impact || "Medium")}">${escapeHtml(labelLevel(c.impact || "Medium"))}</span>
          </div>`
          )
          .join("");
      }
    }

    const archiveEl = $("archive-list");
    const selector = $("edition-selector");
    const editions = Array.isArray(state.index?.editions) ? state.index.editions : [];

    if (selector) {
      const opts = [`<option value="latest">${escapeHtml(t("latestEdition"))}</option>`];
      for (const ed of editions) {
        const selected = ed.edition_id === state.selectedEditionId ? "selected" : "";
        opts.push(
          `<option value="${escapeHtml(ed.edition_id)}" ${selected}>${escapeHtml(ed.generated_at_riyadh)} · ${escapeHtml(ed.edition)}</option>`
        );
      }
      selector.innerHTML = opts.join("");
    }

    if (archiveEl) {
      if (!editions.length) {
        archiveEl.innerHTML = `<div class="empty-state">${escapeHtml(t("emptyArchive"))}</div>`;
      } else {
        archiveEl.innerHTML = editions
          .slice(0, 6)
          .map((ed) => {
            const isActive =
              state.report && ed.edition_id === state.report.edition_id ? "active" : "";
            return `
            <button type="button" class="archive-item ${isActive}" data-load-edition="${escapeHtml(ed.edition_id)}">
              <div class="archive-top">
                <span>${escapeHtml(ed.edition)}</span>
                <span class="mono-meta">${escapeHtml(ed.generated_at_riyadh)}</span>
              </div>
              <div class="archive-headline">${escapeHtml(ed.top_headline || ed.executive_summary || "")}</div>
            </button>`;
          })
          .join("");

        archiveEl.querySelectorAll("[data-load-edition]").forEach((btn) => {
          btn.addEventListener("click", () => {
            loadEdition(btn.getAttribute("data-load-edition") || "latest");
          });
        });
      }
    }
  }

  function renderWire() {
    const container = $("wire-list");
    const r = activeReport();
    if (!container || !r) return;

    const regional = Array.isArray(r.raw_regional_news) ? r.raw_regional_news : [];
    const globalNews = Array.isArray(r.raw_global_news) ? r.raw_global_news : [];

    const regTab = $("wire-tab-regional");
    const globTab = $("wire-tab-global");
    if (regTab) regTab.textContent = `${t("wireRegional")} (${regional.length})`;
    if (globTab) globTab.textContent = `${t("wireGlobal")} (${globalNews.length})`;

    const items = (state.wireTab === "regional" ? regional : globalNews).filter((n) =>
      matchesSearch(`${n.title} ${n.source} ${n.summary}`)
    );

    if (!items.length) {
      container.innerHTML = `<div class="empty-state" style="grid-column:1/-1;">${escapeHtml(t("emptyWire"))}</div>`;
      return;
    }

    container.innerHTML = items
      .map((n) => {
        const href = safeUrl(n.link);
        const titleHtml = href
          ? `<a class="wire-title" href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(n.title)}</a>`
          : `<span class="wire-title">${escapeHtml(n.title)}</span>`;
        return `
        <div class="wire-item">
          ${titleHtml}
          <div class="wire-meta">
            <span><strong>${escapeHtml(n.source || "RSS")}</strong></span>
            ${n.published ? `<span>${escapeHtml(n.published)}</span>` : ""}
          </div>
        </div>`;
      })
      .join("");
  }

  function renderFooter() {
    const r = activeReport();
    if (!r) return;
    $("footer-engine").textContent = `${t("engineLabel")} ${r.provider_used || "Gemini"} · ${t("editionIdLabel")} ${r.edition_id || "latest"}`;

    const groundEl = $("footer-grounding");
    const sources = Array.isArray(r.grounding_sources) ? r.grounding_sources : [];
    if (groundEl && sources.length) {
      groundEl.hidden = false;
      groundEl.innerHTML =
        `<strong>${escapeHtml(t("groundingLabel"))}</strong> ` +
        sources
          .map((s) => {
            const href = safeUrl(s.url);
            return href
              ? `<a class="source-link" href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(s.name || href)}</a>`
              : escapeHtml(s.name || "");
          })
          .join(" · ");
    } else if (groundEl) {
      groundEl.hidden = true;
    }
  }

  function renderPinsUI() {
    const countEl = $("pins-count");
    if (countEl) countEl.textContent = String(state.pins.length);

    const listEl = $("pins-list");
    if (!listEl) return;

    if (!state.pins.length) {
      listEl.innerHTML = `<div class="empty-state">${t("emptyPins")}</div>`;
      return;
    }

    listEl.innerHTML = state.pins
      .map(
        (p) => `
      <div class="pinned-entry">
        <div class="pinned-entry-top">
          <span class="mono-meta">${escapeHtml(p.type)} · ${escapeHtml(p.edition || "")}</span>
          <button type="button" class="pin-btn" data-unpin="${escapeHtml(p.key)}">${escapeHtml(t("removeAction"))}</button>
        </div>
        <h4 class="pinned-entry-title">${escapeHtml(p.title)}</h4>
        <p class="pinned-entry-body">${escapeHtml(p.body)}</p>
        ${p.url ? `<div style="margin-top:6px;"><a class="source-link" href="${escapeHtml(p.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(t("openSource"))} &nearr;</a></div>` : ""}
      </div>`
      )
      .join("");

    listEl.querySelectorAll("[data-unpin]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-unpin");
        state.pins = state.pins.filter((item) => item.key !== key);
        savePins();
        renderAlerts();
        renderTakeaways();
      });
    });
  }

  /* =====================================================================
     3-Minute Voice News Anchor Player (Web Speech API, EN + AR, sentence-chunked)
     ===================================================================== */
  const AUDIO_MAX_SECONDS = 180;
  const AUDIO_SPEEDS = [1.0, 1.25, 1.5, 0.85];

  const audioState = {
    sentences: [],
    currentIndex: 0,
    isPlaying: false,
    isPaused: false,
    speedIdx: 0,
    selectedVoiceUri: "",
    availableVoices: [],
    elapsedSeconds: 0,
    estimatedSeconds: 150,
    timerId: null,
    transcriptOpen: false,
    sessionToken: 0,
  };

  function formatMmSs(totalSec) {
    const clamped = Math.max(0, Math.min(AUDIO_MAX_SECONDS, Math.round(totalSec)));
    const m = Math.floor(clamped / 60);
    const s = clamped % 60;
    return `${m}:${String(s).padStart(2, "0")}`;
  }

  function cleanForSpeech(text) {
    return String(text || "")
      .replace(/https?:\/\/\S+/g, "")
      .replace(/[*_`#|>]/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function splitIntoSentences(text) {
    const cleaned = cleanForSpeech(text);
    if (!cleaned) return [];
    const raw = cleaned.match(/[^.!?؟\n]+[.!?؟]?/g) || [cleaned];
    return raw.map((s) => s.trim()).filter((s) => s.length > 1);
  }

  function buildFallbackSpokenScript(r) {
    if (!r) return "";
    const isAr = state.lang === "ar";
    const parts = [];

    if (isAr) {
      parts.push(`أهلاً بكم في موجز الأخبار. إليكم ملخص ${r.edition || "اليوم"} بتوقيت الرياض.`);
    } else {
      parts.push(`Welcome to your three-minute news briefing. Here is the ${r.edition || "latest edition"} from Riyadh.`);
    }

    if (r.executive_summary) parts.push(r.executive_summary);

    const alerts = Array.isArray(r.urgent_alerts) ? r.urgent_alerts.slice(0, 3) : [];
    if (alerts.length) {
      parts.push(isAr ? "في أبرز العناوين العاجلة." : "Starting with the top urgent headlines.");
      for (const a of alerts) {
        parts.push(`${a.headline}. ${a.summary || ""}`);
      }
    }

    const markets = Array.isArray(r.market_outlook) ? r.market_outlook : [];
    if (markets.length) {
      parts.push(isAr ? "وفي جولة سريعة على الأسواق." : "Turning briefly to the markets.");
      for (const m of markets.slice(0, 6)) {
        const dirText = labelDirection(m.direction);
        parts.push(
          isAr
            ? `${m.asset_class} باتجاه ${dirText}، ${m.main_driver}`
            : `${m.asset_class} is ${dirText}, driven by ${m.main_driver}`
        );
      }
    }

    const firstTakeaway = Array.isArray(r.analyst_takeaways) ? r.analyst_takeaways[0] : null;
    if (firstTakeaway) {
      parts.push(
        isAr
          ? `أهم خطر خفي يجب مراقبته: ${firstTakeaway.hidden_risk}`
          : `The key risk to watch next: ${firstTakeaway.hidden_risk}`
      );
    }

    return parts.join(" ");
  }

  function capSentencesToThreeMinutes(sentences) {
    const maxWords = state.lang === "ar" ? 310 : 380;
    const kept = [];
    let wordCount = 0;
    for (const s of sentences) {
      const w = s.split(/\s+/).filter(Boolean).length;
      if (wordCount + w > maxWords && kept.length >= 2) break;
      kept.push(s);
      wordCount += w;
    }
    return { sentences: kept, wordCount };
  }

  function computeEstimatedDuration(wordCount) {
    const baseWpm = state.lang === "ar" ? 118 : 145;
    const rate = AUDIO_SPEEDS[audioState.speedIdx] || 1.0;
    const secs = Math.round((wordCount / (baseWpm * rate)) * 60);
    return Math.max(15, Math.min(AUDIO_MAX_SECONDS, secs));
  }

  function pickPreferredVoice(voices, lang) {
    const prefix = lang === "ar" ? "ar" : "en";
    const matching = voices.filter((v) => String(v.lang || "").toLowerCase().startsWith(prefix));
    if (!matching.length) return null;

    const scoreVoice = (v) => {
      const name = String(v.name || "").toLowerCase();
      const l = String(v.lang || "").toLowerCase();
      let score = 0;
      if (lang === "ar" && (l === "ar-sa" || l.includes("sa"))) score += 40;
      if (lang === "en" && (l === "en-us" || l === "en-gb")) score += 20;
      if (name.includes("natural") || name.includes("neural") || name.includes("enhanced") || name.includes("premium")) score += 35;
      if (name.includes("siri") || name.includes("google") || name.includes("majed") || name.includes("maged") || name.includes("tarik") || name.includes("samantha") || name.includes("daniel")) score += 25;
      if (v.localService) score += 5;
      return score;
    };

    return [...matching].sort((a, b) => scoreVoice(b) - scoreVoice(a))[0];
  }

  function populateAudioVoices() {
    const select = $("audio-voice-select");
    if (!select) return;
    if (!("speechSynthesis" in window)) {
      select.innerHTML = `<option value="">--</option>`;
      select.disabled = true;
      return;
    }

    const all = window.speechSynthesis.getVoices() || [];
    audioState.availableVoices = all;
    const prefix = state.lang === "ar" ? "ar" : "en";
    const matching = all.filter((v) => String(v.lang || "").toLowerCase().startsWith(prefix));
    const preferred = pickPreferredVoice(all, state.lang);

    const opts = [`<option value="">${escapeHtml(t("audioAutoVoice"))}</option>`];
    for (const v of matching.slice(0, 18)) {
      const label = `${v.name} (${v.lang})`;
      const sel = v.voiceURI === audioState.selectedVoiceUri ? "selected" : "";
      opts.push(`<option value="${escapeHtml(v.voiceURI)}" ${sel}>${escapeHtml(label)}</option>`);
    }
    select.innerHTML = opts.join("");

    if (audioState.selectedVoiceUri && !matching.some((v) => v.voiceURI === audioState.selectedVoiceUri)) {
      audioState.selectedVoiceUri = "";
    }
    if (!audioState.selectedVoiceUri && preferred) {
      select.title = `${t("audioAutoVoice")}: ${preferred.name}`;
    }
  }

  function getSelectedVoice() {
    const all = audioState.availableVoices.length
      ? audioState.availableVoices
      : ("speechSynthesis" in window ? window.speechSynthesis.getVoices() : []);
    if (audioState.selectedVoiceUri) {
      const exact = all.find((v) => v.voiceURI === audioState.selectedVoiceUri);
      if (exact) return exact;
    }
    return pickPreferredVoice(all, state.lang);
  }

  function updateAudioVisuals() {
    const playIcon = $("audio-icon-play");
    const pauseIcon = $("audio-icon-pause");
    const eq = $("audio-eq");
    const fill = $("audio-progress-fill");
    const track = $("audio-progress-track");
    const timeEl = $("audio-time-readout");
    const captionEl = $("audio-caption");
    const speedBtn = $("audio-speed-btn");
    const transBtn = $("audio-transcript-btn");
    const transBox = $("audio-transcript");

    const playing = audioState.isPlaying && !audioState.isPaused;
    if (playIcon && pauseIcon) {
      playIcon.hidden = playing;
      pauseIcon.hidden = !playing;
    }
    if (eq) eq.hidden = !playing;

    const total = audioState.sentences.length || 1;
    const sentencePct = audioState.isPlaying || audioState.isPaused
      ? ((audioState.currentIndex + (playing ? 0.5 : 0)) / total) * 100
      : 0;
    const clampedPct = Math.max(0, Math.min(100, sentencePct));
    if (fill) fill.style.width = `${clampedPct.toFixed(1)}%`;
    if (track) track.setAttribute("aria-valuenow", String(Math.round(clampedPct)));

    if (timeEl) {
      const est = formatMmSs(audioState.estimatedSeconds);
      const cur = formatMmSs(audioState.elapsedSeconds);
      timeEl.textContent = `${cur} / ~${est}`;
    }

    if (captionEl) {
      if (!("speechSynthesis" in window)) {
        captionEl.textContent = t("audioUnsupported");
      } else if (playing && audioState.sentences[audioState.currentIndex]) {
        captionEl.textContent = audioState.sentences[audioState.currentIndex];
      } else if (audioState.isPaused) {
        captionEl.textContent = t("audioPausedCaption");
      } else if (audioState.currentIndex >= audioState.sentences.length && audioState.sentences.length > 0 && audioState.elapsedSeconds > 0) {
        captionEl.textContent = t("audioDoneCaption");
      } else {
        captionEl.textContent = t("audioIdleCaption");
      }
    }

    if (speedBtn) {
      speedBtn.textContent = `${AUDIO_SPEEDS[audioState.speedIdx]}×`;
    }
    if (transBtn) {
      transBtn.textContent = audioState.transcriptOpen ? t("audioHideTranscript") : t("audioTranscriptBtn");
    }
    if (transBox) {
      transBox.hidden = !audioState.transcriptOpen;
      transBox.querySelectorAll(".audio-sentence").forEach((span) => {
        const idx = Number(span.getAttribute("data-s-idx"));
        span.classList.toggle("active", (audioState.isPlaying || audioState.isPaused) && idx === audioState.currentIndex);
      });
    }
  }

  function clearAudioTimer() {
    if (audioState.timerId) {
      clearInterval(audioState.timerId);
      audioState.timerId = null;
    }
  }

  function stopAudio(resetPosition = true) {
    audioState.sessionToken += 1;
    clearAudioTimer();
    if ("speechSynthesis" in window) {
      try {
        window.speechSynthesis.cancel();
      } catch {
        // Ignore browser cancel quirk.
      }
    }
    audioState.isPlaying = false;
    audioState.isPaused = false;
    if (resetPosition) {
      audioState.currentIndex = 0;
      audioState.elapsedSeconds = 0;
    }
    updateAudioVisuals();
  }

  function startAudioTimer() {
    clearAudioTimer();
    audioState.timerId = setInterval(() => {
      if (!audioState.isPlaying || audioState.isPaused) return;
      audioState.elapsedSeconds += 1;
      if (audioState.elapsedSeconds >= AUDIO_MAX_SECONDS) {
        stopAudio(false);
        audioState.currentIndex = audioState.sentences.length;
        updateAudioVisuals();
        return;
      }
      updateAudioVisuals();
    }, 1000);
  }

  function speakSentenceAt(index, token) {
    if (token !== audioState.sessionToken) return;
    if (!("speechSynthesis" in window)) {
      showToast(t("audioUnsupported"));
      return;
    }
    if (index < 0 || index >= audioState.sentences.length) {
      clearAudioTimer();
      audioState.isPlaying = false;
      audioState.isPaused = false;
      audioState.currentIndex = audioState.sentences.length;
      updateAudioVisuals();
      return;
    }

    audioState.currentIndex = index;
    updateAudioVisuals();

    const text = audioState.sentences[index];
    const utt = new SpeechSynthesisUtterance(text);
    const voice = getSelectedVoice();
    if (voice) {
      utt.voice = voice;
      utt.lang = voice.lang;
    } else {
      utt.lang = state.lang === "ar" ? "ar-SA" : "en-US";
    }
    utt.rate = AUDIO_SPEEDS[audioState.speedIdx] || 1.0;
    utt.pitch = 1.0;

    utt.onend = () => {
      if (token !== audioState.sessionToken || !audioState.isPlaying || audioState.isPaused) return;
      speakSentenceAt(index + 1, token);
    };
    utt.onerror = (ev) => {
      if (token !== audioState.sessionToken) return;
      if (ev?.error === "canceled" || ev?.error === "interrupted") return;
      clearAudioTimer();
      audioState.isPlaying = false;
      audioState.isPaused = false;
      updateAudioVisuals();
    };

    try {
      window.speechSynthesis.speak(utt);
    } catch {
      stopAudio(false);
    }
  }

  function playFromSentence(index) {
    if (!("speechSynthesis" in window)) {
      showToast(t("audioUnsupported"));
      return;
    }
    if (!audioState.sentences.length) return;

    audioState.sessionToken += 1;
    const token = audioState.sessionToken;
    try {
      window.speechSynthesis.cancel();
    } catch {
      // Ignore.
    }

    const safeIdx = Math.max(0, Math.min(audioState.sentences.length - 1, index));
    audioState.isPlaying = true;
    audioState.isPaused = false;
    if (safeIdx === 0) {
      audioState.elapsedSeconds = 0;
    } else {
      audioState.elapsedSeconds = Math.round((safeIdx / audioState.sentences.length) * audioState.estimatedSeconds);
    }
    startAudioTimer();
    speakSentenceAt(safeIdx, token);
  }

  function toggleAudioPlay() {
    if (!audioState.sentences.length) return;
    if (audioState.isPlaying && !audioState.isPaused) {
      // Pause reliably across iOS Safari & Chrome by canceling current utterance and holding index.
      audioState.sessionToken += 1;
      clearAudioTimer();
      if ("speechSynthesis" in window) {
        try {
          window.speechSynthesis.cancel();
        } catch {}
      }
      audioState.isPlaying = false;
      audioState.isPaused = true;
      updateAudioVisuals();
      return;
    }

    const startIdx =
      audioState.isPaused && audioState.currentIndex < audioState.sentences.length
        ? audioState.currentIndex
        : 0;
    playFromSentence(startIdx);
  }

  function prepareAudioForActiveReport() {
    stopAudio(true);
    const r = activeReport();
    if (!r) return;

    const rawScript = (r.audio_script && String(r.audio_script).trim()) || buildFallbackSpokenScript(r);
    const rawSentences = splitIntoSentences(rawScript);
    const { sentences, wordCount } = capSentencesToThreeMinutes(rawSentences);
    audioState.sentences = sentences;
    audioState.estimatedSeconds = computeEstimatedDuration(wordCount);

    populateAudioVoices();

    const transBox = $("audio-transcript");
    if (transBox) {
      transBox.innerHTML = sentences
        .map(
          (s, idx) =>
            `<span class="audio-sentence" data-s-idx="${idx}">${escapeHtml(s)}</span>`
        )
        .join(" ");
      transBox.querySelectorAll(".audio-sentence").forEach((span) => {
        span.addEventListener("click", () => {
          const idx = Number(span.getAttribute("data-s-idx"));
          playFromSentence(idx);
        });
      });
    }
    updateAudioVisuals();
  }

  function renderAll() {
    prepareAudioForActiveReport();
    renderTickerStrip();
    renderHeroAndRisk();
    renderAlerts();
    renderArticles();
    renderTrendPanel();
    renderMarketOutlook();
    renderTakeaways();
    renderCatalystsAndArchive();
    renderWire();
    renderFooter();
    renderPinsUI();
  }

  function buildMarkdownExport(r) {
    if (!r) return "";
    const lines = [
      `# ${t("brandName")} — ${r.edition}`,
      `_${r.generated_at_riyadh} | ${r.generated_at_utc}_`,
      "",
      r.executive_summary || "",
      "",
      `## ${t("alertsTitle")}`,
      ...(r.urgent_alerts || []).map(
        (a) => `${a.rank}. **[${labelUrgency(a.urgency)}] ${a.headline}** — ${a.summary} _(${a.source_name})_`
      ),
      "",
      `## ${t("marketsTitle")}`,
      ...(r.market_outlook || []).map(
        (m) => `- **${m.asset_class} (${labelDirection(m.direction)}):** ${m.benchmark} — ${m.main_driver} ${t("watchLabel")} ${m.watch_next}`
      ),
      "",
      `## ${t("takeawaysTitle")}`,
      ...(r.analyst_takeaways || []).map(
        (item, i) => `${i + 1}. **${item.title}** — ${item.analysis} **${t("hiddenRisk")}** ${item.hidden_risk}`
      ),
    ];
    return lines.join("\n");
  }

  async function loadEdition(editionId) {
    try {
      stopAudio(true);
      showBanner("");
      state.selectedEditionId = editionId;
      if (editionId === "latest") {
        state.report = await fetchJson(`${DATA_ROOT}/latest.json`);
      } else {
        const entry = (state.index?.editions || []).find((e) => e.edition_id === editionId);
        const relPath = entry?.path || `history/${editionId}.json`;
        state.report = await fetchJson(`${DATA_ROOT}/${relPath}`);
      }
      if (state.lang === "ar" && !state.report.ar) {
        showBanner(t("noArNotice"));
      }
      renderAll();
    } catch (err) {
      showBanner(`Unable to load briefing data (${err.message}).`);
    }
  }

  function openPinsDrawer(open) {
    const drawer = $("pins-drawer");
    const backdrop = $("pins-backdrop");
    if (!drawer || !backdrop) return;
    drawer.hidden = !open;
    backdrop.hidden = !open;
    document.body.style.overflow = open ? "hidden" : "";
  }

  function bindEvents() {
    $("audio-play-btn")?.addEventListener("click", () => toggleAudioPlay());
    $("audio-stop-btn")?.addEventListener("click", () => stopAudio(true));
    $("audio-prev-btn")?.addEventListener("click", () => {
      if (!audioState.sentences.length) return;
      playFromSentence(Math.max(0, audioState.currentIndex - 1));
    });
    $("audio-next-btn")?.addEventListener("click", () => {
      if (!audioState.sentences.length) return;
      playFromSentence(Math.min(audioState.sentences.length - 1, audioState.currentIndex + 1));
    });
    $("audio-speed-btn")?.addEventListener("click", () => {
      audioState.speedIdx = (audioState.speedIdx + 1) % AUDIO_SPEEDS.length;
      const wordCount = audioState.sentences.join(" ").split(/\s+/).filter(Boolean).length;
      audioState.estimatedSeconds = computeEstimatedDuration(wordCount);
      if (audioState.isPlaying && !audioState.isPaused) {
        playFromSentence(audioState.currentIndex);
      } else {
        updateAudioVisuals();
      }
    });
    $("audio-voice-select")?.addEventListener("change", (ev) => {
      audioState.selectedVoiceUri = ev.target.value || "";
      if (audioState.isPlaying && !audioState.isPaused) {
        playFromSentence(audioState.currentIndex);
      }
    });
    $("audio-transcript-btn")?.addEventListener("click", () => {
      audioState.transcriptOpen = !audioState.transcriptOpen;
      updateAudioVisuals();
    });
    $("audio-progress-track")?.addEventListener("click", (ev) => {
      if (!audioState.sentences.length) return;
      const rect = ev.currentTarget.getBoundingClientRect();
      const ratio = Math.max(0, Math.min(1, (ev.clientX - rect.left) / Math.max(rect.width, 1)));
      const effectiveRatio = state.lang === "ar" ? 1 - ratio : ratio;
      const targetIdx = Math.min(
        audioState.sentences.length - 1,
        Math.floor(effectiveRatio * audioState.sentences.length)
      );
      playFromSentence(targetIdx);
    });

    if ("speechSynthesis" in window) {
      window.speechSynthesis.addEventListener?.("voiceschanged", populateAudioVoices);
      window.speechSynthesis.onvoiceschanged = populateAudioVoices;
    }
    window.addEventListener("beforeunload", () => stopAudio(true));

    $("lang-toggle")?.addEventListener("click", () => {
      stopAudio(true);
      applyLanguage(state.lang === "ar" ? "en" : "ar");
    });

    $("theme-toggle")?.addEventListener("click", () => {
      const cur = document.documentElement.getAttribute("data-theme") || "light";
      applyTheme(cur === "dark" ? "light" : "dark");
    });

    $("edition-selector")?.addEventListener("change", (ev) => {
      loadEdition(ev.target.value || "latest");
    });

    $("global-search")?.addEventListener("input", (ev) => {
      state.searchQuery = ev.target.value || "";
      renderAlerts();
      renderMarketOutlook();
      renderWire();
    });

    document.querySelectorAll("[data-alert-filter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-alert-filter]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.alertFilter = btn.getAttribute("data-alert-filter") || "ALL";
        renderAlerts();
      });
    });

    document.querySelectorAll("[data-article-view]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-article-view]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.articleView = btn.getAttribute("data-article-view") || "split";
        renderArticles();
      });
    });

    document.querySelectorAll("[data-market-filter]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-market-filter]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.marketFilter = btn.getAttribute("data-market-filter") || "ALL";
        renderMarketOutlook();
      });
    });

    document.querySelectorAll("[data-wire-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-wire-tab]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.wireTab = btn.getAttribute("data-wire-tab") || "regional";
        renderWire();
      });
    });

    $("copy-md-btn")?.addEventListener("click", async () => {
      const md = buildMarkdownExport(activeReport());
      if (!md) return;
      try {
        await navigator.clipboard.writeText(md);
        showToast(t("toastCopiedBrief"));
      } catch {
        showToast(t("toastClipboardErr"));
      }
    });

    $("print-btn")?.addEventListener("click", () => window.print());

    $("pins-toggle")?.addEventListener("click", () => openPinsDrawer(true));
    $("pins-close")?.addEventListener("click", () => openPinsDrawer(false));
    $("pins-backdrop")?.addEventListener("click", () => openPinsDrawer(false));

    $("pins-copy")?.addEventListener("click", async () => {
      if (!state.pins.length) return;
      const text = state.pins.map((p) => `- [${p.type}] ${p.title}: ${p.body}`).join("\n");
      try {
        await navigator.clipboard.writeText(text);
        showToast(t("toastCopiedSaved"));
      } catch {
        showToast(t("toastClipboardErr"));
      }
    });

    $("pins-clear")?.addEventListener("click", () => {
      state.pins = [];
      savePins();
      renderAlerts();
      renderTakeaways();
      showToast(t("toastCleared"));
    });

    document.addEventListener("keydown", (ev) => {
      const tag = (ev.target?.tagName || "").toLowerCase();
      const typing = tag === "input" || tag === "textarea" || tag === "select";

      if (ev.key === "Escape") {
        openPinsDrawer(false);
        const search = $("global-search");
        if (search && state.searchQuery) {
          search.value = "";
          state.searchQuery = "";
          renderAlerts();
          renderMarketOutlook();
          renderWire();
        }
        return;
      }
      if (typing) return;
      if (ev.key === "/") {
        ev.preventDefault();
        $("global-search")?.focus();
      } else if (ev.key.toLowerCase() === "t") {
        const cur = document.documentElement.getAttribute("data-theme") || "light";
        applyTheme(cur === "dark" ? "light" : "dark");
      }
    });
  }

  async function boot() {
    initTheme();
    initLanguage();
    bindEvents();
    updateRiyadhClock();
    setInterval(updateRiyadhClock, 1000);

    try {
      const [latest, index, series] = await Promise.all([
        fetchJson(`${DATA_ROOT}/latest.json`),
        fetchJson(`${DATA_ROOT}/index.json`).catch(() => ({ editions: [] })),
        fetchJson(`${DATA_ROOT}/market_series.json`).catch(() => ({ symbols: {} })),
      ]);
      state.report = latest;
      state.index = index;
      state.series = series;
      if (state.lang === "ar" && !state.report.ar) {
        showBanner(t("noArNotice"));
      }
      renderAll();
    } catch (err) {
      showBanner(`Unable to load live briefing data (${err.message}).`);
    }
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
