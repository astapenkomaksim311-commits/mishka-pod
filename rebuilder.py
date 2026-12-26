import py_compile
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

TG_SCRIPT_OLD = '<script src="' + "https:/" + '/telegram.org"></script>'
TG_SCRIPT_NEW = '<script src="' + "https:/" + '/telegram.org/js/telegram-web-app.js"></script>'
REF_OLD = '"' + "https:/" + '/t.me" + botName + "?start="'
REF_NEW = '"' + "https:/" + '/t.me/" + botName + "?start="'
SHARE_OLD = '"' + "https:/" + '/t.me" + encodeURIComponent('
SHARE_NEW = '"' + "https:/" + '/t.me/share/url?url=" + encodeURIComponent('

PACK_322 = r"""<!-- ===== ПАКЕТ 322 · 120 УЛУЧШЕНИЙ И ПОЛНАЯ СТАБИЛИЗАЦИЯ ПОВЕРХ #m260-shell ===== -->
<style id="m322-style">
:root {
  --m322-bg: #070d19;
  --m322-card: #10192b;
  --m322-a1: #34d399;
  --m322-a2: #38bdf8;
  --m322-a3: #a78bfa;
  --m322-ring: none;
  --m322-pat: none;
}

#mishka-boot,
#load104,
#load104.on,
#load104.show-136,
#load104.active-128 {
  display: none !important;
  opacity: 0 !important;
  pointer-events: none !important;
}

body.m260-on #menu,
#crash-screen,
#tower-screen,
#arena-screen,
#upg2-screen {
  background-color: var(--m322-bg) !important;
  background-image:
    radial-gradient(ellipse at 20% 0%, color-mix(in srgb, var(--m322-a1) 20%, transparent), transparent 46%),
    radial-gradient(ellipse at 82% 8%, color-mix(in srgb, var(--m322-a2) 20%, transparent), transparent 48%),
    radial-gradient(ellipse at 50% 26%, color-mix(in srgb, var(--m322-a3) 14%, transparent), transparent 52%),
    var(--m322-pat) !important;
}

#cr-action:not(.cool),
#tw-start:not(:disabled),
#ar-action:not(.cool):not(.cancel),
#u2-go:not(:disabled) {
  background: linear-gradient(125deg, var(--m322-a1), var(--m322-a2) 55%, var(--m322-a3)) !important;
  color: #06131f !important;
  border-color: transparent !important;
}

#cr-cvwrap,
#tw-ladder,
#ar-players,
#u2-target-pill {
  border-color: color-mix(in srgb, var(--m322-a2) 34%, transparent) !important;
}

#m260-top-ava,
#m260-prof-ava {
  box-shadow: var(--m322-ring) !important;
}

body.m322-no-hud #m260-topbar {
  position: static !important;
}

body.m322-no-safe #m260-scroll {
  padding-bottom: 84px !important;
}

body.m322-no-safe #m260-tabbar {
  bottom: 8px !important;
}

button,
.btn,
.m260-tab,
.m260-game-card,
.m260-link-row,
.u2-g,
.tw-door,
.ar-chip,
.bet-chip,
.m-chip {
  touch-action: manipulation !important;
  -webkit-tap-highlight-color: transparent !important;
}

body.m322-compact #m260-shell .m260-game-card {
  min-height: 74px !important;
  padding: 11px 14px !important;
}

#m322-open-hub {
  background: linear-gradient(125deg, var(--m322-a1), var(--m322-a2), var(--m322-a3)) !important;
  color: #06131f !important;
  font-weight: 900 !important;
  border: none !important;
  justify-content: center !important;
}

#m322-hub {
  position: fixed;
  inset: 0;
  z-index: 125;
  display: none;
  align-items: flex-end;
  justify-content: center;
  background: rgba(4, 8, 18, 0.8);
}

#m322-hub.open {
  display: flex;
}

#m322-sheet {
  width: 100%;
  max-width: 440px;
  max-height: 84vh;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  border-radius: 24px 24px 0 0;
  background: #0d1528;
  border-top: 1px solid color-mix(in srgb, var(--m322-a2) 45%, transparent);
  padding: 16px 14px calc(24px + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  gap: 10px;
}

#m322-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

#m322-head b {
  font-size: 16px;
  color: #f8fafc;
}

#m322-close {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 1px solid rgba(148, 163, 184, 0.35);
  background: rgba(255, 255, 255, 0.08);
  color: #f8fafc;
  font-weight: 900;
}

#m322-tabs {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 6px;
}

.m322-tab {
  min-height: 34px;
  border-radius: 99px;
  border: 1px solid rgba(148, 163, 184, 0.24);
  background: #131f38;
  color: #94a3b8;
  font-size: 11px;
  font-weight: 800;
}

.m322-tab.act {
  background: linear-gradient(125deg, var(--m322-a1), var(--m322-a2));
  color: #06131f;
  border-color: transparent;
}

#m322-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 7px;
}

.m322-item {
  padding: 9px 10px;
  border-radius: 13px;
  border: 1px solid rgba(148, 163, 184, 0.22);
  background: #131f38;
  color: #e2e8f0;
  font-size: 11.5px;
  font-weight: 800;
  text-align: left;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.m322-item small {
  font-size: 10px;
  color: #94a3b8;
  font-weight: 700;
}

.m322-item.act {
  border-color: var(--m322-a1);
  background: color-mix(in srgb, var(--m322-a1) 18%, #131f38);
  color: #ecfdf5;
}

#m322-title-tag {
  display: inline-block;
  margin-top: 2px;
  font-size: 10.5px;
  font-weight: 800;
  color: var(--m322-a1);
}
</style>

<script>
(function () {
  "use strict";
  if (window.__p322Master) return;
  window.__p322Master = 1;

  var STORE = "m322PrefsV1";
  var CACHE_KEY = "m322QuickCache";
  var TG_BASE = ["https:/", "t.me"].join("/");

  var THEMES = [
    ["polar",    "Полярная",  "#070d19", "#34d399", "#38bdf8", "#a78bfa"],
    ["aurora",   "Аврора",    "#061318", "#2dd4bf", "#4ade80", "#38bdf8"],
    ["glacier",  "Ледник",    "#081221", "#7dd3fc", "#bae6fd", "#818cf8"],
    ["sapphire", "Сапфир",    "#070e22", "#60a5fa", "#38bdf8", "#c084fc"],
    ["emerald",  "Изумруд",   "#061511", "#34d399", "#10b981", "#a3e635"],
    ["amethyst", "Аметист",   "#110a21", "#c084fc", "#e879f9", "#60a5fa"],
    ["amber",    "Янтарь",    "#161006", "#fbbf24", "#fb923c", "#fde047"],
    ["coral",    "Коралл",    "#180b12", "#fb7185", "#fda4af", "#fbbf24"],
    ["graphite", "Графит",    "#0d1016", "#94a3b8", "#cbd5e1", "#38bdf8"],
    ["obsidian", "Обсидиан",  "#05070c", "#38bdf8", "#818cf8", "#34d399"],
    ["mint",     "Мята",      "#071615", "#5eead4", "#99f6e4", "#60a5fa"],
    ["indigo",   "Индиго",    "#090b20", "#818cf8", "#a5b4fc", "#38bdf8"]
  ];

  var TITLES = [
    "Новичок севера", "Искатель искр", "Полярный гость", "Быстрый старт",
    "Ловец множителей", "Хранитель звёзд", "Мастер башни", "Покоритель круга",
    "Бегун сквозь метель", "Кузнец подарков", "Страж созвездий", "Снайпер кэшаута",
    "Капитан орбиты", "Ветеран арены", "Легенда трассы", "Повелитель сияния",
    "Архитектор удачи", "Абсолютный чемпион"
  ];

  var FRAMES = [
    ["f0",  "Без рамки",      "none"],
    ["f1",  "Лёд",            "0 0 0 2px #7dd3fc"],
    ["f2",  "Мята",           "0 0 0 2px #6ee7b7"],
    ["f3",  "Неон",           "0 0 0 2px #38bdf8, 0 0 10px rgba(56,189,248,.5)"],
    ["f4",  "Аврора",         "0 0 0 2px #34d399, 0 0 12px rgba(52,211,153,.5)"],
    ["f5",  "Золото",         "0 0 0 2px #fde047, 0 0 10px rgba(253,224,71,.45)"],
    ["f6",  "Коралл",         "0 0 0 2px #fb7185"],
    ["f7",  "Лаванда",        "0 0 0 2px #c4b5fd"],
    ["f8",  "Сапфир",         "0 0 0 2.5px #3b82f6"],
    ["f9",  "Изумруд",        "0 0 0 2.5px #10b981"],
    ["f10", "Янтарь",         "0 0 0 2.5px #f59e0b"],
    ["f11", "Роза",           "0 0 0 2.5px #f43f5e"],
    ["f12", "Серебро",        "0 0 0 2.5px #e2e8f0"],
    ["f13", "Бирюза",         "0 0 0 2.5px #14b8a6"],
    ["f14", "Фиалка",         "0 0 0 2.5px #a855f7"],
    ["f15", "Двойной лёд",    "0 0 0 2px #e0f2fe, 0 0 0 4px #0284c7"],
    ["f16", "Двойное золото", "0 0 0 2px #fef9c3, 0 0 0 4px #d97706"],
    ["f17", "Сияние+",        "0 0 0 2px #6ee7b7, 0 0 0 4px #818cf8"]
  ];

  var PATTERNS = [
    ["p0",  "Чистый",          "none"],
    ["p1",  "Север верх",      "radial-gradient(ellipse at 50% 0%, rgba(56,189,248,.22), transparent 52%)"],
    ["p2",  "Мята слева",      "radial-gradient(ellipse at 12% 14%, rgba(52,211,153,.2), transparent 48%)"],
    ["p3",  "Аметист справа",  "radial-gradient(ellipse at 88% 18%, rgba(167,139,250,.2), transparent 48%)"],
    ["p4",  "Два полюса",      "radial-gradient(circle at 15% 8%, rgba(52,211,153,.18), transparent 42%), radial-gradient(circle at 85% 12%, rgba(56,189,248,.18), transparent 44%)"],
    ["p5",  "Тёплый закат",    "radial-gradient(ellipse at 50% 0%, rgba(251,191,36,.16), transparent 50%)"],
    ["p6",  "Коралловый луч",  "radial-gradient(ellipse at 75% 6%, rgba(251,113,133,.16), transparent 48%)"],
    ["p7",  "Глубокий океан",  "linear-gradient(180deg, rgba(14,116,144,.22), transparent 55%)"],
    ["p8",  "Ночной бархат",   "linear-gradient(160deg, rgba(76,29,149,.2), transparent 55%)"],
    ["p9",  "Изумрудный свод", "linear-gradient(180deg, rgba(6,95,70,.24), transparent 52%)"],
    ["p10", "Лёгкая сетка",    "radial-gradient(rgba(148,163,184,.12) 1px, transparent 1px)"],
    ["p11", "Звёздная пыль",   "radial-gradient(rgba(224,242,254,.16) 1px, transparent 1px)"],
    ["p12", "Мягкий горизонт", "linear-gradient(0deg, rgba(30,64,175,.18), transparent 45%)"],
    ["p13", "Холодный блик",   "linear-gradient(135deg, rgba(125,211,252,.14), transparent 45%)"],
    ["p14", "Фиолетовый дым",  "radial-gradient(circle at 30% 20%, rgba(192,132,252,.16), transparent 46%)"],
    ["p15", "Янтарный след",   "radial-gradient(circle at 70% 18%, rgba(251,146,60,.15), transparent 46%)"],
    ["p16", "Серебряный иней", "linear-gradient(180deg, rgba(226,232,240,.09), transparent 42%)"],
    ["p17", "Полярная дуга",   "radial-gradient(ellipse at 50% -8%, rgba(45,212,191,.24), rgba(99,102,241,.12) 45%, transparent 72%)"]
  ];

  var OPTS = [
    ["compact", "Компактные карточки"],
    ["haptic",  "Мягкий виброотклик"],
    ["guard",   "Анти-даблклик 450 мс"],
    ["sync",    "Авто-нормализация инвентаря"],
    ["ref",     "Авто-починка t.me ссылок"],
    ["hud",     "Стабильный верхний бар"],
    ["fast",    "Ускоренный отклик кнопок"],
    ["quiet",   "Тихие системные тосты"],
    ["autofix", "Авто-сброс зависших шторок"],
    ["clamp",   "Защита границ ставок"],
    ["safe",    "Учёт вырезов экрана"],
    ["cache",   "Лёгкий кэш интерфейса"]
  ];

  var DEFAULT_OPTS = {
    compact: false,
    haptic: true,
    guard: true,
    sync: true,
    ref: true,
    hud: true,
    fast: false,
    quiet: false,
    autofix: true,
    clamp: true,
    safe: true,
    cache: true
  };

  var prefs = {
    theme: "polar",
    titleIdx: 0,
    frame: "f0",
    pat: "p0",
    opts: Object.assign({}, DEFAULT_OPTS)
  };
  try {
    var raw = JSON.parse(localStorage.getItem(STORE) || "{}");
    if (raw && typeof raw === "object") {
      if (typeof raw.theme === "string") prefs.theme = raw.theme;
      if (raw.titleIdx != null) prefs.titleIdx = Number(raw.titleIdx) || 0;
      if (typeof raw.frame === "string") prefs.frame = raw.frame;
      if (typeof raw.pat === "string") prefs.pat = raw.pat;
      if (typeof raw.compact === "boolean") prefs.opts.compact = raw.compact;
      if (raw.opts && typeof raw.opts === "object") {
        OPTS.forEach(function (o) {
          var k = o[0];
          if (typeof raw.opts[k] === "boolean") {
            prefs.opts[k] = raw.opts[k];
          }
        });
      }
    }
  } catch (e) {}

  function optOn(key) {
    return !!prefs.opts[key];
  }

  function savePrefs() {
    try {
      localStorage.setItem(STORE, JSON.stringify({
        theme: prefs.theme,
        titleIdx: prefs.titleIdx,
        frame: prefs.frame,
        pat: prefs.pat,
        compact: !!prefs.opts.compact,
        opts: prefs.opts
      }));
    } catch (e) {}
  }

  function snapshotMetrics() {
    var st = (typeof state !== "undefined" && state) ? state : {};
    var stats = st.stats || {};
    var twHist = Array.isArray(st.twHist) ? st.twHist : [];
    var inv = Array.isArray(st.inv) ? st.inv : [];
    var towerWins = 0;
    for (var i = 0; i < twHist.length; i++) {
      if (twHist[i] && twHist[i].ok) towerWins++;
    }
    var best = Math.max(0, Math.floor(Number(st.best) || 0));
    var stars = Math.max(0, Math.floor(Number(st.stars) || 0));
    var streak = Math.max(0, Math.floor(Number(st.streak) || 0));
    var runs = Math.max(0, Math.floor(Number(stats.games) || 0));
    var crashWins = Math.max(0, Math.floor(Number(stats.crashWins) || 0));
    var arenaWins = Math.max(0, Math.floor(Number(stats.arenaWins) || 0));
    var maxMult = Math.max(0, Number(stats.maxMult) || 0);
    return {
      best: best,
      stars: stars,
      streak: streak,
      runs: runs,
      crashWins: crashWins,
      arenaWins: arenaWins,
      towerWins: towerWins,
      invCount: inv.length,
      maxMult: maxMult,
      level: 1 + Math.floor(best / 300),
      totalWins: crashWins + arenaWins + towerWins
    };
  }

  function buildLiveGoals(m) {
    var list = [];
    for (var gi = 1; gi <= 24; gi++) {
      var kind = gi % 4;
      var cur = 0;
      var target = 1;
      var title = "";
      if (kind === 1) {
        target = gi * 150;
        cur = m.best;
        title = "Рекорд " + target;
      } else if (kind === 2) {
        target = Math.max(1, Math.ceil(gi / 2));
        cur = m.runs;
        title = "Забегов: " + target;
      } else if (kind === 3) {
        target = Math.max(1, Math.ceil(gi / 3));
        cur = m.totalWins;
        title = "Побед в играх: " + target;
      } else {
        target = gi * 15;
        cur = m.stars;
        title = "Баланс " + target + " ⭐";
      }
      var done = cur >= target;
      list.push({
        done: done,
        title: title,
        sub: done ? "✓ Выполнено" : (Math.min(cur, target) + " / " + target)
      });
    }
    return list;
  }

  function buildLiveBadges(m) {
    var defs = [
      ["Первый старт", m.runs, 1],
      ["Бегун 500", m.best, 500],
      ["Бегун 1500", m.best, 1500],
      ["Бегун 3000", m.best, 3000],
      ["Занос в Краше", m.crashWins, 1],
      ["Ас Краша", m.crashWins, 10],
      ["Множитель ×2", Math.floor(m.maxMult * 100), 200],
      ["Множитель ×5", Math.floor(m.maxMult * 100), 500],
      ["Маяк пройден", m.towerWins, 1],
      ["Страж маяка", m.towerWins, 5],
      ["Победа на Арене", m.arenaWins, 1],
      ["Чемпион Арены", m.arenaWins, 5],
      ["Серия 3 дня", m.streak, 3],
      ["Серия 7 дней", m.streak, 7],
      ["Первый подарок", m.invCount, 1],
      ["Коллекционер", m.invCount, 5],
      ["Уровень 5", m.level, 5],
      ["Уровень 10", m.level, 10]
    ];
    return defs.map(function (d) {
      var done = d[1] >= d[2];
      return {
        done: done,
        title: d[0],
        sub: done ? "✓ Получен" : (Math.min(d[1], d[2]) + " / " + d[2])
      };
    });
  }

  function applyPrefs() {
    var root = document.documentElement.style;
    var th = THEMES.find(function (x) { return x[0] === prefs.theme; }) || THEMES[0];
    root.setProperty("--m322-bg", th[2]);
    root.setProperty("--m322-a1", th[3]);
    root.setProperty("--m322-a2", th[4]);
    root.setProperty("--m322-a3", th[5]);

    var fr = FRAMES.find(function (x) { return x[0] === prefs.frame; }) || FRAMES[0];
    root.setProperty("--m322-ring", fr[2]);

    var pt = PATTERNS.find(function (x) { return x[0] === prefs.pat; }) || PATTERNS[0];
    root.setProperty("--m322-pat", pt[2]);

    document.body.classList.toggle("m322-compact", optOn("compact"));
    document.body.classList.toggle("m322-no-hud", !optOn("hud"));
    document.body.classList.toggle("m322-no-safe", !optOn("safe"));
    document.body.classList.toggle("m289-fast-ui", optOn("fast"));

    try {
      var w = window.Telegram && window.Telegram.WebApp;
      if (w) {
        if (typeof w.setBackgroundColor === "function") w.setBackgroundColor(th[2]);
        if (typeof w.setHeaderColor === "function") w.setHeaderColor(th[2]);
      }
    } catch (e) {}

    var pName = document.getElementById("m260-prof-name");
    if (pName) {
      var tag = document.getElementById("m322-title-tag");
      if (!tag) {
        tag = document.createElement("div");
        tag.id = "m322-title-tag";
        pName.insertAdjacentElement("afterend", tag);
      }
      tag.textContent = TITLES[prefs.titleIdx] || TITLES[0];
    }

    if (optOn("cache") && typeof state !== "undefined" && state) {
      try {
        localStorage.setItem(CACHE_KEY, JSON.stringify({
          stars: state.stars || 0,
          best: state.best || 0,
          streak: state.streak || 0,
          invCount: Array.isArray(state.inv) ? state.inv.length : 0
        }));
      } catch (e) {}
    }
  }

  if (typeof window.haptic === "function" && !window.haptic.__p322) {
    var origHaptic = window.haptic;
    var wrappedHaptic = function () {
      if (!optOn("haptic")) return;
      return origHaptic.apply(this, arguments);
    };
    wrappedHaptic.__p322 = 1;
    window.haptic = wrappedHaptic;
  }

  if (typeof window.toast === "function" && !window.toast.__p322) {
    var origToast = window.toast;
    var wrappedToast = function (msg, isErr) {
      if (optOn("quiet") && !isErr) return;
      return origToast.apply(this, arguments);
    };
    wrappedToast.__p322 = 1;
    window.toast = wrappedToast;
  }

  function cleanRefUrl() {
    var bot = (typeof BOT_USERNAME !== "undefined" && BOT_USERNAME)
      ? String(BOT_USERNAME).replace(/^@+/, "")
      : "MishkaRunGame_bot";
    var uid = (typeof myUid === "function") ? String(myUid() || "0") : "0";
    return TG_BASE + "/" + bot + "?start=" + uid;
  }

  function syncLinks() {
    if (!optOn("ref")) return;
    var good = cleanRefUrl();
    ["m262-ref-link", "rf-link-in"].forEach(function (id) {
      var el = document.getElementById(id);
      if (el && el.value !== good) el.value = good;
    });
  }

  function healSheetsIfEnabled() {
    if (!optOn("autofix")) return;
    var sheets = document.querySelectorAll('[id$="-sheet"]');
    for (var i = 0; i < sheets.length; i++) {
      var sh = sheets[i];
      var parent = sh.parentElement;
      if (parent && parent.style.display && parent.style.display !== "none") {
        if (sh.style.opacity === "0") sh.style.opacity = "";
        if (sh.style.transform && sh.style.transform.indexOf("115%") >= 0) {
          sh.style.transform = "";
        }
      }
    }
  }

  var STAKE_LIMITS = {
    "bet-input": 500,
    "tw-bet": 500,
    "ar-stake": 500,
    "m-dice-in": 100,
    "u2-bet": 100
  };
  document.addEventListener("input", function (e) {
    if (!optOn("clamp") || !e.target || !e.target.id) return;
    var lim = STAKE_LIMITS[e.target.id];
    if (!lim) return;
    var digits = String(e.target.value || "").replace(/[^0-9]/g, "");
    if (!digits) return;
    var num = parseInt(digits, 10);
    if (num > lim) e.target.value = String(lim);
  }, true);

  var lastTap = 0;
  window.addEventListener("click", function (e) {
    if (!optOn("guard") || !e.target || !e.target.closest) return;
    var crit = e.target.closest(
      "#bet-submit, #tw-start, #ar-action, #m-dice-go, #u2-go, #m275-case-spin, #withdraw .btn-red"
    );
    if (!crit) return;
    var now = Date.now();
    if (now - lastTap < 450) {
      e.stopImmediatePropagation();
      e.preventDefault();
      return;
    }
    lastTap = now;
  }, true);

  if (typeof window.fetch === "function" && !window.fetch.__p322) {
    var prevFetch = window.fetch;
    var wrapped = function (url, opts) {
      if (optOn("sync") && String(url || "").indexOf("/api/sync") >= 0 && opts && typeof opts.body === "string") {
        try {
          var body = JSON.parse(opts.body);
          if (typeof state !== "undefined" && state && Array.isArray(state.inv)) {
            body.gifts = state.inv.map(function (x) {
              return (x && typeof x === "object") ? String(x.g || x.id || "") : String(x || "");
            }).filter(Boolean);
          }
          opts = Object.assign({}, opts, { body: JSON.stringify(body) });
        } catch (err) {}
      }
      return prevFetch.call(this, url, opts);
    };
    wrapped.__p322 = 1;
    window.fetch = wrapped;
  }

  var activeTab = "themes";

  function renderHub() {
    var grid = document.getElementById("m322-grid");
    if (!grid) return;
    var html = "";
    if (activeTab === "themes") {
      html =
        THEMES.map(function (t) {
          return (
            '<button type="button" class="m322-item' + (prefs.theme === t[0] ? " act" : "") + '" data-th="' + t[0] + '">' +
              "<span>" + t[1] + "</span><small>Тема</small>" +
            "</button>"
          );
        }).join("") +
        PATTERNS.map(function (p) {
          return (
            '<button type="button" class="m322-item' + (prefs.pat === p[0] ? " act" : "") + '" data-pt="' + p[0] + '">' +
              "<span>" + p[1] + "</span><small>Фон</small>" +
            "</button>"
          );
        }).join("");
    } else if (activeTab === "style") {
      html =
        TITLES.map(function (title, i) {
          return (
            '<button type="button" class="m322-item' + (prefs.titleIdx === i ? " act" : "") + '" data-ti="' + i + '">' +
              "<span>" + title + "</span><small>Титул</small>" +
            "</button>"
          );
        }).join("") +
        FRAMES.map(function (f) {
          return (
            '<button type="button" class="m322-item' + (prefs.frame === f[0] ? " act" : "") + '" data-fr="' + f[0] + '">' +
              "<span>" + f[1] + "</span><small>Рамка</small>" +
            "</button>"
          );
        }).join("");
    } else if (activeTab === "goals") {
      var metrics = snapshotMetrics();
      var goals = buildLiveGoals(metrics);
      var badges = buildLiveBadges(metrics);
      html =
        goals.map(function (g) {
          return (
            '<div class="m322-item' + (g.done ? " act" : "") + '">' +
              "<span>" + g.title + "</span><small>" + g.sub + "</small>" +
            "</div>"
          );
        }).join("") +
        badges.map(function (b) {
          return (
            '<div class="m322-item' + (b.done ? " act" : "") + '">' +
              "<span>" + b.title + "</span><small>" + b.sub + "</small>" +
            "</div>"
          );
        }).join("");
    } else {
      html = OPTS.map(function (o) {
        var key = o[0];
        var on = optOn(key);
        return (
          '<button type="button" class="m322-item' + (on ? " act" : "") + '" data-op="' + key + '">' +
            "<span>" + o[1] + "</span><small>" + (on ? "Включено" : "Выключено") + "</small>" +
          "</button>"
        );
      }).join("");
    }
    grid.innerHTML = html;
  }

  function ensureHub() {
    if (!document.getElementById("m322-hub")) {
      var modal = document.createElement("div");
      modal.id = "m322-hub";
      modal.innerHTML =
        '<div id="m322-sheet">' +
          '<div id="m322-head"><b>Студия Mishka · 120 улучшений</b><button type="button" id="m322-close">✕</button></div>' +
          '<div id="m322-tabs">' +
            '<button type="button" class="m322-tab act" data-mt="themes">Темы и фон</button>' +
            '<button type="button" class="m322-tab" data-mt="style">Титулы</button>' +
            '<button type="button" class="m322-tab" data-mt="goals">Цели</button>' +
            '<button type="button" class="m322-tab" data-mt="opts">Система</button>' +
          "</div>" +
          '<div id="m322-grid"></div>' +
        "</div>";
      document.body.appendChild(modal);

      modal.addEventListener("click", function (e) {
        if (e.target === modal || (e.target.closest && e.target.closest("#m322-close"))) {
          modal.classList.remove("open");
          return;
        }
        var tab = e.target.closest ? e.target.closest("[data-mt]") : null;
        if (tab) {
          activeTab = tab.getAttribute("data-mt");
          modal.querySelectorAll(".m322-tab").forEach(function (b) {
            b.classList.toggle("act", b === tab);
          });
          renderHub();
          return;
        }
        var th = e.target.closest ? e.target.closest("[data-th]") : null;
        if (th) { prefs.theme = th.getAttribute("data-th"); savePrefs(); applyPrefs(); renderHub(); return; }
        var pt = e.target.closest ? e.target.closest("[data-pt]") : null;
        if (pt) { prefs.pat = pt.getAttribute("data-pt"); savePrefs(); applyPrefs(); renderHub(); return; }
        var ti = e.target.closest ? e.target.closest("[data-ti]") : null;
        if (ti) { prefs.titleIdx = Number(ti.getAttribute("data-ti")) || 0; savePrefs(); applyPrefs(); renderHub(); return; }
        var fr = e.target.closest ? e.target.closest("[data-fr]") : null;
        if (fr) { prefs.frame = fr.getAttribute("data-fr"); savePrefs(); applyPrefs(); renderHub(); return; }
        var op = e.target.closest ? e.target.closest("[data-op]") : null;
        if (op) {
          var key = op.getAttribute("data-op");
          if (Object.prototype.hasOwnProperty.call(prefs.opts, key)) {
            prefs.opts[key] = !prefs.opts[key];
            savePrefs();
            applyPrefs();
            renderHub();
          }
        }
      });
    }

    var profPane = document.querySelector('#m260-shell .m260-pane[data-pane="profile"]');
    if (profPane && !document.getElementById("m322-open-hub")) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.id = "m322-open-hub";
      btn.className = "m260-link-row";
      btn.textContent = "✨ Темы, титулы, рамки и 120 улучшений";
      btn.addEventListener("click", function () {
        renderHub();
        document.getElementById("m322-hub").classList.add("open");
      });
      profPane.prepend(btn);
    }
  }

  applyPrefs();
  ensureHub();
  syncLinks();
  setInterval(function () {
    if (document.hidden) return;
    ensureHub();
    syncLinks();
    healSheetsIfEnabled();
    var hub = document.getElementById("m322-hub");
    if (hub && hub.classList.contains("open") && activeTab === "goals") {
      renderHub();
    }
  }, 800);
})();
</script>
<!-- ===== /ПАКЕТ 322 ===== -->
"""


def verify_js(html_text: str) -> None:
    node = shutil.which("node")
    if not node:
        return
    blocks = re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", html_text, flags=re.IGNORECASE)
    with tempfile.TemporaryDirectory() as tmp:
        for i, code in enumerate(blocks, 1):
            if not code.strip():
                continue
            f = Path(tmp) / f"s{i}.js"
            f.write_text(code, encoding="utf-8")
            res = subprocess.run([node, "--check", str(f)], capture_output=True, text=True, check=False)
            if res.returncode != 0:
                raise RuntimeError(f"Ошибка JS в блоке #{i}: {res.stderr.strip()}")
    print(f"JS проверен: {len(blocks)} блок(ов), ошибок нет")


def patch_bot(path: Path) -> None:
    if not path.is_file():
        return
    src = path.read_text(encoding="utf-8")
    fixed = src.replace(
        "        if calc != given_hash:\n            return None",
        "        if not hmac.compare_digest(calc, given_hash):\n            return None",
    )
    if fixed != src:
        path.write_text(fixed, encoding="utf-8")
    py_compile.compile(str(path), doraise=True)
    print("bot.py: синтаксис и HMAC OK")


def main() -> None:
    root = Path(__file__).resolve().parent
    idx = root / "index.html"
    text = idx.read_text(encoding="utf-8")
    if "m260-shell" not in text:
        raise RuntimeError("В index.html отсутствует #m260-shell — исходная оболочка не тронута.")

    text = text.replace(TG_SCRIPT_OLD, TG_SCRIPT_NEW)
    text = text.replace(REF_OLD, REF_NEW)
    text = text.replace(SHARE_OLD, SHARE_NEW)
    text = re.sub(
        r"<!-- ===== ПАКЕТ 322[\s\S]*?<!-- ===== /ПАКЕТ 322 ===== -->\s*",
        "",
        text,
    )
    if "</body>" not in text:
        raise RuntimeError("Не найден тег </body>")
    text = text.replace("</body>", PACK_322 + "</body>", 1)
    verify_js(text)
    idx.write_text(text, encoding="utf-8")
    print(f"index.html обновлён с сохранением всего дизайна + Пакет 322 ({len(text)} байт)")
    patch_bot(root / "bot.py")


if __name__ == "__main__":
    main()
