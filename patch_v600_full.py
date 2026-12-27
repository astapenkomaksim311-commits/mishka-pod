#!/usr/bin/env python3
import datetime
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(".")
INDEX_PATH = ROOT / "index.html"
BOT_PATH = ROOT / "bot.py"

V600_CSS = r"""/* @V600:CSS:START */
:root {
  --v6-bg: #070b18;
  --v6-card: rgba(16, 23, 44, 0.86);
  --v6-line: rgba(138, 174, 255, 0.18);
  --v6-text: #f3f7ff;
  --v6-muted: #93a7cc;
  --v6-cyan: #38e2ff;
  --v6-mint: #34f5b5;
  --v6-gold: #ffd45e;
  --v6-violet: #9d78ff;
  --v6-rose: #ff5d7a;
}

#menu {
  justify-content: flex-start !important;
  padding: calc(64px + env(safe-area-inset-top)) 12px calc(28px + env(safe-area-inset-bottom)) !important;
  gap: 0 !important;
}
#menu > h1,
#menu > .tagline,
#menu > .rec-line,
#menu > button,
#menu > .btn-row {
  display: none !important;
}

#v6-menu-root {
  width: 100%;
  max-width: 390px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.v6-hero {
  background: linear-gradient(145deg, rgba(22, 34, 68, 0.92), rgba(11, 16, 34, 0.94));
  border: 1px solid var(--v6-line);
  border-radius: 20px;
  padding: 13px 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
}
.v6-hero-l {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}
.v6-title {
  font-size: 18px;
  font-weight: 900;
  color: #fff;
  line-height: 1.15;
}
.v6-sub {
  font-size: 11px;
  color: var(--v6-muted);
  margin-top: 2px;
}
.v6-inv-pill {
  border: 1px solid rgba(255, 212, 94, 0.42);
  background: rgba(255, 212, 94, 0.14);
  color: var(--v6-gold);
  border-radius: 12px;
  padding: 8px 10px;
  font-size: 12px;
  font-weight: 800;
  white-space: nowrap;
  pointer-events: auto;
}
.v6-grid2 {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}
.v6-grid3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}
.v6-tile {
  border: 1px solid var(--v6-line);
  border-radius: 16px;
  padding: 12px 10px;
  background: var(--v6-card);
  color: #fff;
  text-align: left;
  display: flex;
  flex-direction: column;
  gap: 3px;
  pointer-events: auto;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.25);
}
.v6-tile:active { transform: scale(0.97); }
.v6-tile .ic { font-size: 22px; line-height: 1.1; }
.v6-tile .nm { font-size: 14px; font-weight: 900; }
.v6-tile .ds { font-size: 10px; color: rgba(255, 255, 255, 0.72); }
.v6-tile.t-run { background: linear-gradient(145deg, #1b4ea8, #102a5c); }
.v6-tile.t-crash { background: linear-gradient(145deg, #0d6f56, #08332b); }
.v6-tile.t-tower { background: linear-gradient(145deg, #5935a8, #281652); }
.v6-tile.t-arena { background: linear-gradient(145deg, #9b2c46, #431220); }
.v6-tile.center { align-items: center; text-align: center; padding: 11px 6px; }
.v6-pass-banner {
  border: 1px solid rgba(255, 212, 94, 0.5);
  background: linear-gradient(120deg, rgba(120, 78, 14, 0.85), rgba(44, 30, 82, 0.92));
  border-radius: 16px;
  padding: 12px 14px;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  pointer-events: auto;
}
.v6-pass-banner:active { transform: scale(0.98); }

.v6-modal {
  background: radial-gradient(ellipse at 50% 0%, rgba(36, 56, 128, 0.45), #060914 64%) !important;
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  padding: calc(56px + env(safe-area-inset-top)) 12px calc(30px + env(safe-area-inset-bottom)) !important;
}
.v6-box {
  width: 100%;
  max-width: 380px;
  background: var(--v6-card);
  border: 1px solid var(--v6-line);
  border-radius: 18px;
  padding: 13px;
  margin-bottom: 10px;
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.v6-between {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.v6-badge {
  font-size: 11px;
  font-weight: 800;
  padding: 4px 9px;
  border-radius: 999px;
  background: rgba(56, 226, 255, 0.14);
  border: 1px solid rgba(56, 226, 255, 0.34);
  color: #8eeeff;
}
.v6-act {
  border: none;
  border-radius: 13px;
  padding: 12px;
  font-size: 14px;
  font-weight: 900;
  color: #071018;
  background: linear-gradient(135deg, #38e2ff, #34f5b5);
  width: 100%;
  pointer-events: auto;
}
.v6-act.gold { background: linear-gradient(135deg, #ffe07d, #f59e0b); color: #1b1102; }
.v6-act.violet { background: linear-gradient(135deg, #a78bfa, #6d28d9); color: #fff; }
.v6-act.red { background: linear-gradient(135deg, #fb7185, #be123c); color: #fff; }
.v6-act.dark { background: rgba(255, 255, 255, 0.1); color: #fff; border: 1px solid var(--v6-line); }
.v6-act:disabled { opacity: 0.45; }

.v6-tabs {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 6px;
  width: 100%;
  max-width: 380px;
  margin-bottom: 10px;
}
.v6-tab {
  border: 1px solid var(--v6-line);
  background: rgba(255, 255, 255, 0.05);
  color: var(--v6-muted);
  border-radius: 12px;
  padding: 9px;
  font-size: 13px;
  font-weight: 800;
  pointer-events: auto;
}
.v6-tab.on {
  background: rgba(56, 226, 255, 0.18);
  border-color: var(--v6-cyan);
  color: #fff;
}

.v6-reel-wrap {
  position: relative;
  width: 100%;
  height: 92px;
  overflow: hidden;
  border-radius: 14px;
  background: #070b17;
  border: 1px solid rgba(157, 120, 255, 0.35);
}
.v6-reel-pin {
  position: absolute;
  top: 0;
  bottom: 0;
  left: 50%;
  width: 3px;
  margin-left: -1.5px;
  background: #ffd45e;
  box-shadow: 0 0 12px #ffd45e;
  z-index: 3;
}
.v6-reel-track {
  display: flex;
  align-items: center;
  height: 100%;
  gap: 6px;
  padding: 0 6px;
  will-change: transform;
}
.v6-reel-cell {
  flex: 0 0 74px;
  height: 74px;
  border-radius: 12px;
  background: rgba(24, 34, 64, 0.92);
  border: 1px solid rgba(255, 255, 255, 0.14);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  font-weight: 900;
  font-size: 12px;
  color: #fff;
}
.v6-reel-cell.hi { border-color: #ffd45e; background: rgba(74, 52, 16, 0.85); color: #ffe07d; }
.v6-odds-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 6px;
}
.v6-odd {
  border-radius: 10px;
  padding: 7px 9px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  font-weight: 700;
}

.v6-wheel-box {
  position: relative;
  width: 210px;
  height: 210px;
  margin: 4px auto;
}
.v6-ring {
  width: 210px;
  height: 210px;
  border-radius: 50%;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 0 28px rgba(52, 245, 181, 0.2);
}
.v6-ring-inner {
  width: 146px;
  height: 146px;
  border-radius: 50%;
  background: #090e1f;
  border: 1px solid var(--v6-line);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 8px;
}
.v6-needle {
  position: absolute;
  inset: 0;
  pointer-events: none;
  transition: transform 3.8s cubic-bezier(0.12, 0.86, 0.16, 1);
}
.v6-needle::before {
  content: "";
  position: absolute;
  top: -8px;
  left: 50%;
  transform: translateX(-50%);
  border-left: 9px solid transparent;
  border-right: 9px solid transparent;
  border-top: 16px solid #ffd45e;
  filter: drop-shadow(0 0 8px #ffd45e);
}

.v6-dice-arena {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 8px;
  background: #080d1d;
  border: 1px solid var(--v6-line);
  border-radius: 16px;
  padding: 12px;
}
.v6-die-pair {
  display: flex;
  justify-content: center;
  gap: 6px;
}
.v6-die {
  width: 44px;
  height: 44px;
  border-radius: 11px;
  background: linear-gradient(145deg, #f8fbff, #cbd5e1);
  color: #0f172a;
  font-size: 22px;
  font-weight: 900;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
}
.v6-die.spin {
  animation: v6DieSpin 0.16s linear infinite;
}
@keyframes v6DieSpin {
  0% { transform: rotate(-10deg) scale(0.94); }
  50% { transform: rotate(10deg) scale(1.06); }
  100% { transform: rotate(-10deg) scale(0.94); }
}

.v6-progress {
  width: 100%;
  height: 9px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.08);
  overflow: hidden;
}
.v6-progress > i {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #38e2ff, #9d78ff, #ffd45e);
  transition: width 0.25s ease;
}

#crash-screen {
  background: radial-gradient(ellipse at 50% 10%, #16285a 0%, #090f24 58%, #050812 100%) !important;
}
#cr-bets {
  background: rgba(9, 14, 32, 0.88) !important;
  border-color: rgba(116, 156, 255, 0.22) !important;
}
/* @V600:CSS:END */"""

V600_JS = r"""/* @V600:JS:START */
(() => {
  "use strict";
  if (window.__v600Loaded) return;
  window.__v600Loaded = 1;

  const STATS_KEY = "mishkaStatsV6";
  const QCACHE_KEY = "mishkaQuestsV6";
  const CASE_TABLES = {
    basic: {
      name: "Снежный кейс",
      icon: "❄️",
      price: 25,
      odds: [, [5, 28], [10, 12], [20, 6],
, [100, 2], [300, 0.7], [1000, 0.3]
      ]
    },
    rare: {
      name: "Неоновый кейс",
      icon: "💎",
      price: 100,
      odds: [, [25, 25], [50, 10], [100, 6],
, [400, 2], [1000, 0.8], [2500, 0.2]
      ]
    },
    legend: {
      name: "Легендарный кейс",
      icon: "👑",
      price: 500,
      odds: [, [100, 22], [250, 10], [500, 6],
, [2000, 2], [5000, 0.8], [15000, 0.2]
      ]
    }
  };

  const GIFTS = [
    { id: "5170233102089322756", name: "Мишка", emoji: "🧸", price: 18 },
    { id: "5170145012310081615", name: "Сердечко", emoji: "💝", price: 18 },
    { id: "5168103777563050263", name: "Роза", emoji: "🌹", price: 30 },
    { id: "5170250947678437525", name: "Подарок", emoji: "🎁", price: 30 },
    { id: "5170144170496491616", name: "Торт", emoji: "🎂", price: 60 },
    { id: "6028601630662853006", name: "Шампанское", emoji: "🍾", price: 60 },
    { id: "5170314324215857265", name: "Букет", emoji: "💐", price: 60 },
    { id: "5170564780938756245", name: "Ракета", emoji: "🚀", price: 60 },
    { id: "5170690322832818290", name: "Кольцо", emoji: "💍", price: 120 },
    { id: "5168043875654172773", name: "Кубок", emoji: "🏆", price: 120 },
    { id: "5170521118301225164", name: "Бриллиант", emoji: "💎", price: 120 }
  ];

  CASE_TABLES.basic.odds = [, [5, 28], [10, 12], [20, 6],
, [100, 2], [300, 0.7], [1000, 0.3]
  ];
  CASE_TABLES.rare.odds = [, [25, 25], [50, 10], [100, 6],
, [400, 2], [1000, 0.8], [2500, 0.2]
  ];
  CASE_TABLES.legend.odds = [, [100, 22], [250, 10], [500, 6],
, [2000, 2], [5000, 0.8], [15000, 0.2]
  ];

  function getInitData() {
    if (window.tg && window.tg.initData) return window.tg.initData;
    try {
      const q = new URLSearchParams((location.hash || "").replace(/^#/, ""));
      return q.get("tgWebAppData") || "";
    } catch (_) {
      return "";
    }
  }

  function todayMsk() {
    return new Date(Date.now() + 3 * 3600000).toISOString().slice(0, 10);
  }

  function loadStats() {
    let ext = {};
    try { ext = JSON.parse(localStorage.getItem(STATS_KEY) || "{}"); } catch (_) {}
    const base = (window.state && window.state.stats) || {};
    return {
      games: Math.max(Number(base.games || 0), Number(ext.games || 0)),
      best: Math.max(Number((window.state && window.state.best) || 0), Number(ext.best || 0)),
      crashWins: Math.max(Number(base.crashWins || 0), Number(ext.crashWins || 0)),
      maxMult: Math.max(Number(base.maxMult || 0), Number(ext.maxMult || 0)),
      arenaWins: Math.max(Number(base.arenaWins || 0), Number(ext.arenaWins || 0)),
      casesOpened: Number(ext.casesOpened || 0),
      upgWins: Number(ext.upgWins || 0),
      diceWins: Number(ext.diceWins || 0)
    };
  }

  function bumpStat(key, val, isMax) {
    const s = loadStats();
    if (isMax) s[key] = Math.max(Number(s[key] || 0), Number(val || 0));
    else s[key] = Number(s[key] || 0) + Number(val || 1);
    try { localStorage.setItem(STATS_KEY, JSON.stringify(s)); } catch (_) {}
    if (window.state && window.state.stats && key in window.state.stats) {
      window.state.stats[key] = s[key];
      saveState();
    }
  }

  function setStarsNow(val) {
    if (val == null || Number.isNaN(Number(val))) return;
    window.state.stars = Math.max(0, Math.floor(Number(val)));
    saveState();
    updateHUD();
    const invCnt = document.getElementById("v6-inv-cnt");
    if (invCnt) invCnt.textContent = String((window.state.inv || []).length);
  }

  function bumpQuestLocal(kind, val, isMax) {
    const day = todayMsk();
    let cache = null;
    try { cache = JSON.parse(localStorage.getItem(QCACHE_KEY) || "null"); } catch (_) {}
    if (!cache || cache.day !== day || !Array.isArray(cache.qs)) return;
    let changed = false;
    let gained = 0;
    cache.qs.forEach((q) => {
      if (q.done || q.kind !== kind) return;
      const nxt = isMax
        ? Math.max(Number(q.prog || 0), Number(val || 0))
        : Number(q.prog || 0) + Number(val || 1);
      if (nxt !== q.prog) {
        q.prog = Math.min(q.goal, nxt);
        changed = true;
      }
      if (q.prog >= q.goal) {
        q.done = true;
        gained += Number(q.rew || 0);
      }
    });
    if (cache.qs.every((q) => q.done) && !cache.bonus) {
      cache.bonus = true;
      gained += 3;
    }
    if (changed) {
      try { localStorage.setItem(QCACHE_KEY, JSON.stringify(cache)); } catch (_) {}
      if (gained > 0) {
        setStarsNow((window.state.stars || 0) + gained);
        toast("✅ Задание выполнено! +" + gained + " ⭐");
        sfx("win");
      }
    }
  }

  function openV6Modal(id, title, sub) {
    let m = document.getElementById(id);
    if (!m) {
      m = document.createElement("div");
      m.id = id;
      m.className = "modal v6-modal";
      m.innerHTML =
        '<button class="close-modal" onclick="closeModal(\'' + id + '\')">✕</button>' +
        '<div class="modal-header">' + title + '</div>' +
        '<div class="modal-sub">' + sub + '</div>' +
        '<div id="' + id + '-body" style="width:100%;display:flex;flex-direction:column;align-items:center"></div>';
      document.body.appendChild(m);
    }
    m.style.display = "flex";
    return document.getElementById(id + "-body");
  }

  /* 1. КЕЙСЫ: предпросмотр наград + лента прокрутки */
  let caseSpinning = false;
  window.openCases500 = function (selectedTier) {
    if (caseSpinning) return;
    sfx("click");
    const body = openV6Modal("v6-cases", "📦 Кейсы", "Выбери кейс, посмотри все награды и шансы, затем крути ленту.");
    if (!selectedTier) {
      body.innerHTML = Object.keys(CASE_TABLES).map((tid) => {
        const t = CASE_TABLES[tid];
        return (
          '<div class="v6-box" style="cursor:pointer" onclick="openCases500(\'' + tid + '\')">' +
            '<div class="v6-between">' +
              '<div style="display:flex;align-items:center;gap:10px">' +
                '<span style="font-size:28px">' + t.icon + '</span>' +
                '<div><div style="font-weight:900;font-size:15px">' + t.name + '</div>' +
                '<div style="font-size:11px;color:#93a7cc">Нажми, чтобы открыть состав</div></div>' +
              '</div>' +
              '<span class="v6-badge">' + t.price + ' ⭐</span>' +
            '</div>' +
          '</div>'
        );
      }).join("");
      return;
    }
    const t = CASE_TABLES[selectedTier];
    body.innerHTML =
      '<div class="v6-box">' +
        '<div class="v6-between">' +
          '<button class="v6-act dark" style="width:auto;padding:6px 10px;font-size:12px" onclick="openCases500()">← К списку</button>' +
          '<b>' + t.icon + " " + t.name + '</b>' +
          '<span class="v6-badge">' + t.price + ' ⭐</span>' +
        '</div>' +
        '<div class="v6-reel-wrap">' +
          '<div class="v6-reel-pin"></div>' +
          '<div id="v6-reel-track" class="v6-reel-track">' +
            t.odds.concat(t.odds).slice(0, 12).map((o) =>
              '<div class="v6-reel-cell' + (o[0] >= t.price * 2 ? " hi" : "") + '">' + (o[0] > 0 ? o[0] + " ⭐" : "Пусто") + '</div>'
            ).join("") +
          '</div>' +
        '</div>' +
        '<button id="v6-case-spin" class="v6-act violet" onclick="spinCaseV6(\'' + selectedTier + '\')">Крутить за ' + t.price + ' ⭐</button>' +
        '<div id="v6-case-out" style="text-align:center;font-weight:800;font-size:13px"></div>' +
      '</div>' +
      '<div class="v6-box">' +
        '<div style="font-weight:800;font-size:13px">Возможные награды и шансы</div>' +
        '<div class="v6-odds-grid">' +
          t.odds.map((o) =>
            '<div class="v6-odd"><span>' + (o[0] > 0 ? "⭐ " + o[0] : "Пусто") + '</span><span style="color:#ffd45e">' + o[1] + '%</span></div>'
          ).join("") +
        '</div>' +
      '</div>';
  };

  window.spinCaseV6 = async function (tier) {
    if (caseSpinning) return;
    const t = CASE_TABLES[tier];
    if (!t) return;
    if ((window.state.stars || 0) < t.price) {
      toast("Не хватает звёзд", true);
      return;
    }
    caseSpinning = true;
    const btn = document.getElementById("v6-case-spin");
    const out = document.getElementById("v6-case-out");
    if (btn) btn.disabled = true;
    if (out) out.textContent = "Крутим ленту…";
    const r = await apiPost("/api/case/open", { initData: getInitData(), tier });
    if (!r || !r.ok) {
      caseSpinning = false;
      if (btn) btn.disabled = false;
      toast(r && r.error === "stars" ? "Не хватает звёзд" : "Сервер недоступен", true);
      return;
    }
    const strip = Array.isArray(r.strip) && r.strip.length ? r.strip : [r.win];
    const winIdx = Number.isInteger(r.winIdx) ? r.winIdx : 0;
    const track = document.getElementById("v6-reel-track");
    if (track) {
      track.style.transition = "none";
      track.style.transform = "translate3d(0,0,0)";
      track.innerHTML = strip.map((v) =>
        '<div class="v6-reel-cell' + (v >= t.price * 2 ? " hi" : "") + '">' + (v > 0 ? "⭐ " + v : "Пусто") + '</div>'
      ).join("");
      const wrapW = track.parentElement ? track.parentElement.clientWidth : 320;
      const cellStep = 80;
      const jitter = Math.floor((Math.random() - 0.5) * 26);
      const targetX = -(winIdx * cellStep + 37 - wrapW / 2 + jitter);
      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          track.style.transition = "transform 3.6s cubic-bezier(0.12, 0.85, 0.18, 1)";
          track.style.transform = "translate3d(" + targetX.toFixed(1) + "px,0,0)";
        });
      });
    }
    setTimeout(() => {
      setStarsNow(r.stars);
      bumpStat("casesOpened", 1, false);
      bumpQuestLocal("case", 1, false);
      if (out) {
        out.style.color = r.win > 0 ? "#34f5b5" : "#ff8a9e";
        out.textContent = r.win > 0 ? "🎉 Выигрыш: +" + r.win + " ⭐ (начислено)" : "Выпало пусто — попробуй ещё";
      }
      if (r.win > 0) {
        sfx("win");
        haptic("success");
      }
      caseSpinning = false;
      if (btn) btn.disabled = false;
    }, 3650);
  };

  /* 2. АПГРЕЙД С КРУГОМ ШАНСОВ, СТРЕЛКОЙ И ИНВЕНТАРЁМ */
  let upgTab = "upg";
  let upgGiftId = GIFTS[0].id;
  let upgStake = 10;
  let upgBusy = false;

  window.openUpgrade500 = function (tab) {
    if (tab) upgTab = tab;
    sfx("click");
    const body = openV6Modal("v6-upg", "⬆️ Апгрейд и инвентарь", "Выигранные подарки сразу попадают в твой инвентарь.");
    const inv = Array.isArray(window.state.inv) ? window.state.inv : [];
    const tabsHtml =
      '<div class="v6-tabs">' +
        '<button class="v6-tab' + (upgTab === "upg" ? " on" : "") + '" onclick="openUpgrade500(\'upg\')">🎯 Апгрейд</button>' +
        '<button class="v6-tab' + (upgTab === "inv" ? " on" : "") + '" onclick="openUpgrade500(\'inv\')">🎒 Инвентарь (' + inv.length + ')</button>' +
      '</div>';

    if (upgTab === "inv") {
      if (!inv.length) {
        body.innerHTML = tabsHtml + '<div class="v6-box" style="text-align:center;color:#93a7cc">Инвентарь пуст — выиграй подарок в Апгрейде</div>';
        return;
      }
      body.innerHTML = tabsHtml + inv.map((gid) => {
        const g = GIFTS.find((x) => x.id === String(gid)) || { id: String(gid), name: "Подарок", emoji: "🎁", price: 18 };
        return (
          '<div class="v6-box">' +
            '<div class="v6-between">' +
              '<div style="display:flex;align-items:center;gap:10px">' +
                '<span style="font-size:28px">' + g.emoji + '</span>' +
                '<div><div style="font-weight:900">' + g.name + '</div><div style="font-size:11px;color:#93a7cc">Цена продажи: ' + g.price + ' ⭐</div></div>' +
              '</div>' +
            '</div>' +
            '<div class="v6-grid2">' +
              '<button class="v6-act gold" style="padding:9px;font-size:12px" onclick="sellGiftV6(\'' + g.id + '\')">Продать +' + g.price + ' ⭐</button>' +
              '<button class="v6-act violet" style="padding:9px;font-size:12px" onclick="withdrawGiftV6(\'' + g.id + '\',\'' + g.name + '\')">Вывести</button>' +
            '</div>' +
          '</div>'
        );
      }).join("");
      return;
    }

    const g = GIFTS.find((x) => x.id === upgGiftId) || GIFTS[0];
    const chance = Math.min(95, Math.max(1, Number(((upgStake / g.price) * 92).toFixed(2))));
    const deg = (chance / 100) * 360;
    body.innerHTML =
      tabsHtml +
      '<div class="v6-box">' +
        '<div class="v6-wheel-box">' +
          '<div id="v6-upg-ring" class="v6-ring" style="background:conic-gradient(#34f5b5 0deg ' + deg.toFixed(2) + 'deg, #1b2442 ' + deg.toFixed(2) + 'deg 360deg)">' +
            '<div class="v6-ring-inner">' +
              '<div style="font-size:32px">' + g.emoji + '</div>' +
              '<div id="v6-upg-pct" style="font-size:20px;font-weight:900;color:#34f5b5">' + chance.toFixed(1) + '%</div>' +
              '<div style="font-size:11px;color:#93a7cc">' + g.name + ' · ' + g.price + ' ⭐</div>' +
            '</div>' +
          '</div>' +
          '<div id="v6-upg-needle" class="v6-needle"></div>' +
        '</div>' +
        '<input id="v6-upg-stake" type="number" min="1" max="100" value="' + upgStake + '" style="width:100%;padding:10px;border-radius:12px;border:1px solid #334a78;background:#0a1124;color:#fff;font-size:18px;font-weight:900;text-align:center;pointer-events:auto">' +
        '<div class="v6-grid3">' +
          '<button class="v6-act dark" style="padding:8px" onclick="setUpgStakeV6(10)">10</button>' +
          '<button class="v6-act dark" style="padding:8px" onclick="setUpgStakeV6(50)">50</button>' +
          '<button class="v6-act dark" style="padding:8px" onclick="setUpgStakeV6(100)">100</button>' +
        '</div>' +
        '<button id="v6-upg-go" class="v6-act" onclick="rollUpgradeV6()">Крутить стрелку за ' + upgStake + ' ⭐</button>' +
        '<div id="v6-upg-out" style="text-align:center;font-weight:800;font-size:13px"></div>' +
      '</div>' +
      '<div class="p5-gift-grid">' +
        GIFTS.map((it) =>
          '<div class="p5-gift' + (it.id === upgGiftId ? " sel" : "") + '" onclick="pickUpgV6(\'' + it.id + '\')">' +
            '<div style="font-size:26px">' + it.emoji + '</div>' +
            '<div style="font-size:12px;font-weight:800">' + it.name + '</div>' +
            '<div style="font-size:11px;color:#ffd45e">⭐ ' + it.price + '</div>' +
          '</div>'
        ).join("") +
      '</div>';
    const inp = document.getElementById("v6-upg-stake");
    if (inp) {
      inp.addEventListener("input", () => {
        upgStake = Math.max(1, Math.min(100, parseInt(inp.value, 10) || 1));
        const ch = Math.min(95, Math.max(1, (upgStake / g.price) * 92));
        const d2 = (ch / 100) * 360;
        const ring = document.getElementById("v6-upg-ring");
        const pct = document.getElementById("v6-upg-pct");
        const go = document.getElementById("v6-upg-go");
        if (ring) ring.style.background = "conic-gradient(#34f5b5 0deg " + d2.toFixed(2) + "deg, #1b2442 " + d2.toFixed(2) + "deg 360deg)";
        if (pct) pct.textContent = ch.toFixed(1) + "%";
        if (go) go.textContent = "Крутить стрелку за " + upgStake + " ⭐";
      });
    }
  };

  window.setUpgStakeV6 = function (n) {
    if (upgBusy) return;
    upgStake = n;
    openUpgrade500("upg");
  };
  window.pickUpgV6 = function (gid) {
    if (upgBusy) return;
    upgGiftId = gid;
    openUpgrade500("upg");
  };

  window.rollUpgradeV6 = async function () {
    if (upgBusy) return;
    upgBusy = true;
    const go = document.getElementById("v6-upg-go");
    const out = document.getElementById("v6-upg-out");
    if (go) go.disabled = true;
    const r = await apiPost("/api/upgrade/roll", { initData: getInitData(), stake: upgStake, gift_id: upgGiftId });
    if (!r || !r.ok) {
      upgBusy = false;
      if (go) go.disabled = false;
      toast(r && r.error === "stars" ? "Не хватает звёзд" : "Сервер недоступен", true);
      return;
    }
    const ch = Number(r.chance || 10);
    const winZone = (ch / 100) * 360;
    const landing = r.win
      ? 2 + Math.random() * Math.max(1, winZone - 4)
      : Math.min(358, winZone + 4 + Math.random() * Math.max(1, 352 - winZone));
    const needle = document.getElementById("v6-upg-needle");
    if (needle) {
      needle.style.transition = "none";
      needle.style.transform = "rotate(0deg)";
      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          needle.style.transition = "transform 3.8s cubic-bezier(0.12, 0.86, 0.16, 1)";
          needle.style.transform = "rotate(" + (1800 + landing).toFixed(1) + "deg)";
        });
      });
    }
    setTimeout(() => {
      setStarsNow(r.stars);
      if (r.win) {
        window.state.inv = Array.isArray(window.state.inv) ? window.state.inv : [];
        window.state.inv.push(String(r.gift.id));
        saveState();
        updateHUD();
        bumpStat("upgWins", 1, false);
        if (out) {
          out.style.color = "#34f5b5";
          out.textContent = "🎉 " + r.gift.emoji + " " + r.gift.name + " добавлен в Инвентарь!";
        }
        sfx("win");
        haptic("success");
      } else {
        if (out) {
          out.style.color = "#ff8a9e";
          out.textContent = "Мимо зелёного сектора — попробуй ещё";
        }
      }
      upgBusy = false;
      if (go) go.disabled = false;
      const invTab = document.querySelector("#v6-upg .v6-tab:nth-child(2)");
      if (invTab) invTab.textContent = "🎒 Инвентарь (" + (window.state.inv || []).length + ")";
    }, 3850);
  };

  window.sellGiftV6 = async function (gid) {
    const r = await apiPost("/api/inv/sell", { initData: getInitData(), gift_id: gid });
    if (r && r.ok) {
      window.state.inv = Array.isArray(r.inv) ? r.inv : [];
      setStarsNow(r.stars);
      toast("💰 Продано за +" + r.sold + " ⭐");
      openUpgrade500("inv");
    } else {
      toast("Не удалось продать подарок", true);
    }
  };

  window.withdrawGiftV6 = async function (gid, name) {
    const r = await apiPost("/api/request", { initData: getInitData(), req: { type: "gift", id: gid, gift: name } });
    if (r && r.ok) {
      const idx = (window.state.inv || []).indexOf(gid);
      if (idx >= 0) window.state.inv.splice(idx, 1);
      saveState();
      updateHUD();
      toast("🎁 Заявка на вывод подарка отправлена");
      openUpgrade500("inv");
    } else {
      toast("Не удалось оформить вывод", true);
    }
  };

  /* 3. MISHKA PASS С МГНОВЕННОЙ ФИКСАЦИЕЙ НАГРАД */
  let passCache = null;
  function renderPassBody() {
    const body = document.getElementById("v6-pass-body");
    if (!body || !passCache) return;
    const r = passCache;
    const levels = r.levels || [];
    const pct = Math.min(100, Math.round((Number(r.xp || 0) / Math.max(1, Number(r.maxXp || 1))) * 100));
    const firstOpen = levels.find((lv) => r.curLvl >= lv.lvl && (!(r.claimFree || []).includes(lv.lvl) || (r.royal && !(r.claimRoyal || []).includes(lv.lvl))));
    body.innerHTML =
      '<div class="v6-box">' +
        '<div class="v6-between"><b>Уровень ' + r.curLvl + " из " + levels.length + '</b><span class="v6-badge">' + r.xp + " / " + r.maxXp + ' XP</span></div>' +
        '<div class="v6-progress"><i style="width:' + pct + '%"></i></div>' +
        '<div class="v6-grid2">' +
          '<button class="v6-act" style="padding:9px;font-size:12px" onclick="claimAllPassV6()">Забрать всё</button>' +
          (firstOpen ? '<button class="v6-act dark" style="padding:9px;font-size:12px" onclick="scrollPassLvlV6(' + firstOpen.lvl + ')">К ур. ' + firstOpen.lvl + '</button>' : "") +
        '</div>' +
        (r.royal ? '<div style="text-align:center;font-size:12px;color:#ffd45e;font-weight:800">👑 Королевская дорожка активна</div>' : '<button class="v6-act gold" onclick="buyPass500()">Открыть Royal за ' + r.price + ' ⭐</button>') +
      '</div>' +
      levels.map((lv) => {
        const fDone = (r.claimFree || []).includes(lv.lvl);
        const rDone = (r.claimRoyal || []).includes(lv.lvl);
        const unlocked = r.curLvl >= lv.lvl;
        return (
          '<div id="v6-plvl-' + lv.lvl + '" class="v6-box" style="padding:10px 12px;border-color:' + (unlocked ? "rgba(52,245,181,0.38)" : "rgba(138,174,255,0.14)") + '">' +
            '<div class="v6-between">' +
              '<b>Ур. ' + lv.lvl + '</b>' +
              '<span style="font-size:12px;color:' + (fDone ? "#34f5b5" : "#cbd5e1") + '">Free: ' + lv.free.label + (fDone ? " ✓" : "") + '</span>' +
              '<span style="font-size:12px;color:' + (rDone ? "#34f5b5" : "#ffd45e") + '">Royal: ' + lv.royal.label + (rDone ? " ✓" : "") + '</span>' +
            '</div>' +
            (unlocked && (!fDone || (r.royal && !rDone))
              ? '<button class="v6-act gold" style="padding:8px;font-size:12px" onclick="claimOnePassV6(' + lv.lvl + ')">Забрать награду</button>'
              : "") +
          '</div>'
        );
      }).join("");
  }

  window.scrollPassLvlV6 = function (lvl) {
    const el = document.getElementById("v6-plvl-" + lvl);
    if (el) el.scrollIntoView({ behavior: "smooth", block: "center" });
  };

  window.openPass500 = async function () {
    sfx("click");
    const body = openV6Modal("v6-pass", "👑 Mishka Pass", "Опыт начисляется во всех режимах, награды фиксируются сразу.");
    if (passCache) renderPassBody();
    else body.innerHTML = '<div class="v6-box" style="text-align:center">Загружаю сезон…</div>';
    const r = await apiPost("/api/pass/state", { initData: getInitData() });
    if (r && r.ok) {
      passCache = r;
      renderPassBody();
    }
  };

  window.claimOnePassV6 = async function (lvl) {
    if (!passCache) return;
    const needFree = !(passCache.claimFree || []).includes(lvl);
    const needRoyal = passCache.royal && !(passCache.claimRoyal || []).includes(lvl);
    if (needFree) {
      const rf = await apiPost("/api/pass/claim", { initData: getInitData(), lvl, track: "free" });
      if (rf && rf.ok) {
        passCache.claimFree.push(lvl);
        setStarsNow(rf.stars);
      }
    }
    if (needRoyal) {
      const rr = await apiPost("/api/pass/claim", { initData: getInitData(), lvl, track: "royal" });
      if (rr && rr.ok) {
        passCache.claimRoyal.push(lvl);
        setStarsNow(rr.stars);
      }
    }
    sfx("win");
    renderPassBody();
  };

  window.claimAllPassV6 = async function () {
    const r = await apiPost("/api/pass/claim_all", { initData: getInitData() });
    if (r && r.ok) {
      setStarsNow(r.stars);
      toast("👑 Забрано наград: " + r.count);
      const fresh = await apiPost("/api/pass/state", { initData: getInitData() });
      if (fresh && fresh.ok) passCache = fresh;
      renderPassBody();
    } else {
      toast("Нет незабранных наград", true);
    }
  };

  /* 4. КОСТИ-ДУЭЛЬ: 4 ОТДЕЛЬНЫХ КУБИКА И ЧЕСТНОЕ ×2.0 */
  let diceStake = 10;
  let diceBusy = false;
  window.openDiceV6 = function () {
    sfx("click");
    const body = openV6Modal("v6-dice", "🎲 Кости-дуэль", "Брось 2 кубика против бота. Сумма выше — выплата ×2.00.");
    body.innerHTML =
      '<div class="v6-box">' +
        '<div class="v6-dice-arena">' +
          '<div style="text-align:center">' +
            '<div style="font-size:11px;color:#93a7cc;margin-bottom:6px">Твои кубики</div>' +
            '<div class="v6-die-pair"><div id="v6-d-m1" class="v6-die">5</div><div id="v6-d-m2" class="v6-die">4</div></div>' +
            '<div id="v6-d-msum" style="font-size:12px;font-weight:800;margin-top:6px;color:#34f5b5">Сумма: 9</div>' +
          '</div>' +
          '<div style="font-weight:900;color:#ffd45e">VS</div>' +
          '<div style="text-align:center">' +
            '<div style="font-size:11px;color:#93a7cc;margin-bottom:6px">Кубики бота</div>' +
            '<div class="v6-die-pair"><div id="v6-d-b1" class="v6-die">3</div><div id="v6-d-b2" class="v6-die">4</div></div>' +
            '<div id="v6-d-bsum" style="font-size:12px;font-weight:800;margin-top:6px;color:#93a7cc">Сумма: 7</div>' +
          '</div>' +
        '</div>' +
        '<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:6px">' +
          [5, 10, 25, 50, 100].map((v) =>
            '<button class="v6-act ' + (v === diceStake ? "gold" : "dark") + '" style="padding:8px 4px;font-size:12px" onclick="setDiceV6(' + v + ')">' + v + '</button>'
          ).join("") +
        '</div>' +
        '<button id="v6-dice-go" class="v6-act violet" onclick="rollDiceV6()">Бросить за ' + diceStake + ' ⭐ (выплата ' + (diceStake * 2) + ' ⭐)</button>' +
        '<div id="v6-dice-res" style="text-align:center;font-weight:800;font-size:14px"></div>' +
      '</div>';
  };
  window.setDiceV6 = function (v) {
    if (diceBusy) return;
    diceStake = v;
    openDiceV6();
  };
  window.rollDiceV6 = async function () {
    if (diceBusy) return;
    if ((window.state.stars || 0) < diceStake) {
      toast("Не хватает звёзд", true);
      return;
    }
    diceBusy = true;
    const ids = ["v6-d-m1", "v6-d-m2", "v6-d-b1", "v6-d-b2"];
    ids.forEach((id) => { const el = document.getElementById(id); if (el) el.classList.add("spin"); });
    const go = document.getElementById("v6-dice-go");
    const resEl = document.getElementById("v6-dice-res");
    if (go) go.disabled = true;
    const r = await apiPost("/api/dice", { initData: getInitData(), bet: diceStake });
    setTimeout(() => {
      ids.forEach((id) => { const el = document.getElementById(id); if (el) el.classList.remove("spin"); });
      diceBusy = false;
      if (go) go.disabled = false;
      if (!r || !r.ok) {
        toast(r && r.error === "stars" ? "Не хватает звёзд" : "Сервер недоступен", true);
        return;
      }
      const md = r.myDice || [Math.max(1, Math.floor(r.you / 2)), Math.max(1, r.you - Math.floor(r.you / 2))];
      const bd = r.botDice || [Math.max(1, Math.floor(r.bot / 2)), Math.max(1, r.bot - Math.floor(r.bot / 2))];
      document.getElementById("v6-d-m1").textContent = String(md[0]);
      document.getElementById("v6-d-m2").textContent = String(md[1]);
      document.getElementById("v6-d-b1").textContent = String(bd[0]);
      document.getElementById("v6-d-b2").textContent = String(bd[1]);
      document.getElementById("v6-d-msum").textContent = "Сумма: " + r.you;
      document.getElementById("v6-d-bsum").textContent = "Сумма: " + r.bot;
      setStarsNow(r.stars);
      if (r.result === "win") {
        bumpStat("diceWins", 1, false);
        bumpQuestLocal("dice", 1, false);
        if (resEl) { resEl.style.color = "#34f5b5"; resEl.textContent = "🏆 Победа! +" + r.win + " ⭐"; }
        sfx("win");
        haptic("success");
      } else if (resEl) {
        resEl.style.color = "#ff8a9e";
        resEl.textContent = "Поражение −" + diceStake + " ⭐";
      }
    }, 650);
  };

  /* 5. ЗАДАНИЯ ДНЯ С МГНОВЕННЫМ СОХРАНЕНИЕМ */
  function renderQuestsFrom(data) {
    const body = document.getElementById("v6-quests-body");
    if (!body || !data || !Array.isArray(data.qs)) return;
    body.innerHTML = data.qs.map((q) => {
      const pct = Math.min(100, Math.round((Number(q.prog || 0) / Math.max(1, Number(q.goal || 1))) * 100));
      return (
        '<div class="v6-box" style="border-color:' + (q.done ? "rgba(52,245,181,0.45)" : "rgba(138,174,255,0.16)") + '">' +
          '<div class="v6-between"><b>' + escH(q.txt) + '</b><span class="v6-badge" style="color:' + (q.done ? "#34f5b5" : "#ffd45e") + '">' + (q.done ? "✓ Выполнено +" + q.rew + " ⭐" : "+" + q.rew + " ⭐") + '</span></div>' +
          '<div class="v6-progress"><i style="width:' + pct + '%"></i></div>' +
          '<div style="font-size:11px;color:#93a7cc">' + q.prog + " / " + q.goal + '</div>' +
        '</div>'
      );
    }).join("") +
      '<div class="v6-box"><div class="v6-between"><b>🏁 Финиш дня (все 3 задания)</b><span class="v6-badge">' + (data.bonus ? "✓ Получено +3 ⭐" : "+3 ⭐") + '</span></div></div>';
  }

  window.openQuestsV6 = async function () {
    sfx("click");
    openV6Modal("v6-quests", "📋 Задания дня", "Выполненные задания сохраняются и начисляются мгновенно.");
    const day = todayMsk();
    let local = null;
    try { local = JSON.parse(localStorage.getItem(QCACHE_KEY) || "null"); } catch (_) {}
    if (local && local.day === day) renderQuestsFrom(local);
    const r = await apiPost("/api/quests", { initData: getInitData() });
    if (r && r.ok) {
      const merged = { day, qs: r.qs || [], bonus: !!r.bonus };
      if (local && local.day === day && Array.isArray(local.qs)) {
        merged.qs = merged.qs.map((srvQ) => {
          const locQ = local.qs.find((x) => x.id === srvQ.id);
          if (locQ && locQ.done && !srvQ.done) return locQ;
          return srvQ;
        });
        merged.bonus = merged.bonus || !!local.bonus;
      }
      try { localStorage.setItem(QCACHE_KEY, JSON.stringify(merged)); } catch (_) {}
      setStarsNow(r.stars);
      renderQuestsFrom(merged);
    }
  };

  /* 6. ОБНОВЛЁННАЯ СТАТИСТИКА */
  window.renderStats = function () {
    sfx("click");
    const s = loadStats();
    const body = openV6Modal("v6-stats", "📊 Статистика игрока", "Все показатели обновляются сразу после раунда.");
    const items = [
      ["Забегов в Раннере", s.games],
      ["Рекорд забега", Math.floor(s.best)],
      ["Побед в Краше", s.crashWins],
      ["Лучший множитель", "x" + Number(s.maxMult || 0).toFixed(2)],
      ["Побед в Арене", s.arenaWins],
      ["Открыто кейсов", s.casesOpened],
      ["Успешных апгрейдов", s.upgWins],
      ["Побед в Костях", s.diceWins],
      ["Подарков в инвентаре", (window.state.inv || []).length]
    ];
    body.innerHTML = '<div class="v6-grid2" style="width:100%;max-width:380px">' +
      items.map((it) => '<div class="v6-box" style="margin:0;padding:10px 12px"><span style="color:#93a7cc;font-size:11px">' + it[0] + '</span><b style="font-size:18px;color:#ffd45e">' + it[1] + '</b></div>').join("") +
      '</div>';
  };

  /* 7. КРАШ: РАЗНЫЕ ЦВЕТА ИКСОВ И ЗАПРЕТ ЛОЖНОГО x25.00 В ТОСТЕ */
  window.crColor = function (m) {
    const v = Number(m) || 1;
    if (v < 1.5) return "#94a3b8";
    if (v < 2.0) return "#38e2ff";
    if (v < 4.0) return "#34f5b5";
    if (v < 10.0) return "#fb923c";
    return "#ffd45e";
  };

  const origToast = window.toast;
  window.toast = function (msg, isErr) {
    const s = String(msg || "");
    if (s.includes("Ракета взорвалась на x25.00") || s.includes("Ракета взорвалась на x24.9")) {
      return;
    }
    return origToast.call(this, msg, isErr);
  };

  const origCashout = window.doCashout;
  if (typeof origCashout === "function") {
    window.doCashout = async function () {
      const res = await origCashout.apply(this, arguments);
      if (window.crCashed && Number(window.crFrozen) > 0) {
        bumpStat("crashWins", 1, false);
        bumpStat("maxMult", Number(window.crFrozen), true);
        if (Number(window.crFrozen) >= 2) bumpQuestLocal("crashx2", 1, false);
      }
      return res;
    };
  }

  /* 8. НОВОЕ МЕНЮ */
  function buildNewMenu() {
    const menu = document.getElementById("menu");
    if (!menu) return;
    let root = document.getElementById("v6-menu-root");
    if (!root) {
      root = document.createElement("div");
      root.id = "v6-menu-root";
      menu.prepend(root);
    }
    const adminHtml = (typeof isAdmin === "function" && isAdmin())
      ? '<button class="v6-act gold" onclick="renderAdmin()">🔔 Заявки игроков (админ)</button>'
      : "";
    const invLen = (window.state && Array.isArray(window.state.inv)) ? window.state.inv.length : 0;
    root.innerHTML =
      '<div class="v6-hero">' +
        '<div class="v6-hero-l">' +
          (typeof avaHTML === "function" ? avaHTML((window.state && window.state.avatar) || "snow", 42) : "🐻") +
          '<div>' +
            '<div class="v6-title">Mishka Club</div>' +
            '<div class="v6-sub">Рекорд забега: ' + Math.floor((window.state && window.state.best) || 0) + '</div>' +
          '</div>' +
        '</div>' +
        '<button class="v6-inv-pill" onclick="openUpgrade500(\'inv\')">🎒 ' + invLen + '</button>' +
      '</div>' +
      '<div class="v6-grid2">' +
        '<button class="v6-tile t-run" onclick="startRunner()"><span class="ic">🏂</span><span class="nm">Раннер 3D</span><span class="ds">Зимние трассы</span></button>' +
        '<button class="v6-tile t-crash" onclick="openCrash()"><span class="ic">🚀</span><span class="nm">Краш</span><span class="ds">Успей забрать икс</span></button>' +
        '<button class="v6-tile t-tower" onclick="openTower()"><span class="ic">🏰</span><span class="nm">Башня</span><span class="ds">9 этажей наград</span></button>' +
        '<button class="v6-tile t-arena" onclick="openArena()"><span class="ic">🏟</span><span class="nm">Арена</span><span class="ds">Общий банк</span></button>' +
      '</div>' +
      '<div class="v6-grid3">' +
        '<button class="v6-tile center" onclick="openCases500()"><span class="ic">📦</span><span class="nm">Кейсы</span></button>' +
        '<button class="v6-tile center" onclick="openUpgrade500(\'upg\')"><span class="ic">⬆️</span><span class="nm">Апгрейд</span></button>' +
        '<button class="v6-tile center" onclick="openDiceV6()"><span class="ic">🎲</span><span class="nm">Кости ×2</span></button>' +
      '</div>' +
      '<button class="v6-pass-banner" onclick="openPass500()">' +
        '<div style="text-align:left">' +
          '<div style="font-size:15px;font-weight:900">👑 Mishka Pass</div>' +
          '<div style="font-size:11px;color:#ffe6a3">15 уровней звёзд и подарков</div>' +
        '</div>' +
        '<span class="v6-badge" style="color:#ffe6a3;border-color:rgba(255,212,94,0.45)">Открыть →</span>' +
      '</button>' +
      '<div class="v6-grid3">' +
        '<button class="v6-tile center" onclick="openQuestsV6()"><span class="ic">📋</span><span class="nm">Задания</span></button>' +
        '<button class="v6-tile center" onclick="renderGifts()"><span class="ic">🎁</span><span class="nm">Подарки</span></button>' +
        '<button class="v6-tile center" onclick="dailyBonus()"><span class="ic">🔥</span><span class="nm">Бонус дня</span></button>' +
        '<button class="v6-tile center" onclick="topUpStars()"><span class="ic">⭐</span><span class="nm">Пополнить</span></button>' +
        '<button class="v6-tile center" onclick="openWithdraw()"><span class="ic">💸</span><span class="nm">Вывод</span></button>' +
        '<button class="v6-tile center" onclick="renderAvatars()"><span class="ic">✨</span><span class="nm">Аватары</span></button>' +
        '<button class="v6-tile center" onclick="openLeaderboard()"><span class="ic">🏆</span><span class="nm">Лидеры</span></button>' +
        '<button class="v6-tile center" onclick="renderStats()"><span class="ic">📊</span><span class="nm">Стата</span></button>' +
        '<button class="v6-tile center" onclick="renderPromo()"><span class="ic">🎟</span><span class="nm">Промо</span></button>' +
      '</div>' +
      '<button class="v6-act dark" onclick="inviteFriend()">🤝 Пригласить друга (+10 ⭐ и 5%)</button>' +
      adminHtml;
  }

  buildNewMenu();
  const prevHud = window.updateHUD;
  if (typeof prevHud === "function") {
    window.updateHUD = function () {
      const out = prevHud.apply(this, arguments);
      buildNewMenu();
      return out;
    };
  }
})();
/* @V600:JS:END */"""


FIXED_CASE_ODDS = (
    "  CASE_TABLES.basic.odds = [[0, 48], [5, 28], [10, 12], [20, 6], [40, 3], [100, 2], [300, 0.7], [1000, 0.3]];\n"
    "  CASE_TABLES.rare.odds = [[0, 52], [25, 25], [50, 10], [100, 6], [200, 4], [400, 2], [1000, 0.8], [2500, 0.2]];\n"
    "  CASE_TABLES.legend.odds = [[0, 55], [100, 22], [250, 10], [500, 6], [1000, 4], [2000, 2], [5000, 0.8], [15000, 0.2]];"
)


def patch_index(html: str) -> list[str]:
    changes: list[str] = []
    html = re.sub(r"\n*/\* @V600:CSS:START \*/.*?/\* @V600:CSS:END \*/\n*", "\n", html, flags=re.DOTALL)
    html = re.sub(r"\n*/\* @V600:JS:START \*/.*?/\* @V600:JS:END \*/\n*", "\n", html, flags=re.DOTALL)
    js_clean = re.sub(
        r"  CASE_TABLES\.basic\.odds = .*?CASE_TABLES\.legend\.odds = .*?;",
        FIXED_CASE_ODDS,
        V600_JS,
        flags=re.DOTALL,
    )
    js_clean = re.sub(
        r"odds:\s*\[[^\]]*,\s*\[",
        "odds: [[0, 0], [",
        js_clean,
        flags=re.DOTALL,
    )
    js_clean = js_clean.replace(",\n,", ", [0, 0],")
    if "/* @PACK500:UI:CSS:END */" in html:
        html = html.replace("/* @PACK500:UI:CSS:END */", f"/* @PACK500:UI:CSS:END */\n{V600_CSS}", 1)
        changes.append("добавлены стили v600")
    if "/* @PACK500:UI:JS:END */" in html:
        html = html.replace("/* @PACK500:UI:JS:END */", f"/* @PACK500:UI:JS:END */\n{js_clean}", 1)
        changes.append("подключена логика v600")
    INDEX_PATH.write_text(html, encoding="utf-8")
    return changes


def patch_bot(text: str) -> list[str]:
    if '"inv": rec.get("inv", [])' in text:
        return ["инвентарь в /api/sync уже передаётся клиенту"]
    return ["без изменений"]


def verify() -> int:
    subprocess.run([sys.executable, "-m", "py_compile", str(BOT_PATH)], check=True)
    html = INDEX_PATH.read_text(encoding="utf-8")
    ok = 0
    for attrs, body in re.findall(r"<script(\s[^>]*)?>(.*?)</script>", html, re.DOTALL | re.IGNORECASE):
        if re.search(r"\bsrc\s*=", attrs or "", re.IGNORECASE) or not body.strip():
            continue
        if re.search(r'type\s*=\s*["\']application/(?:ld\+)?json["\']', attrs or "", re.IGNORECASE):
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
            tmp.write(body)
            tpath = Path(tmp.name)
        try:
            subprocess.run(["node", "--check", str(tpath)], check=True)
            ok += 1
        finally:
            tpath.unlink(missing_ok=True)
    return ok


def main() -> None:
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = ROOT / "backups" / f"v600_{stamp}"
    bak.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BOT_PATH, bak / "bot.py")
    shutil.copy2(INDEX_PATH, bak / "index.html")
    try:
        ic = patch_index(INDEX_PATH.read_text(encoding="utf-8"))
        bc = patch_bot(BOT_PATH.read_text(encoding="utf-8"))
        cnt = verify()
        print("index.html:", ic)
        print("bot.py:", bc)
        print(f"Проверено <script>: {cnt} | Бэкап: {bak}")
    except Exception as exc:
        shutil.copy2(bak / "bot.py", BOT_PATH)
        shutil.copy2(bak / "index.html", INDEX_PATH)
        print(f"ОШИБКА, выполнен откат: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
