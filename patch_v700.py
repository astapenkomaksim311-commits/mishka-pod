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

V700_CSS = r"""/* @V700:CSS:START */
:root {
  --v7-bg: #050814;
  --v7-surface: rgba(15, 22, 44, 0.88);
  --v7-surface-2: rgba(23, 33, 64, 0.86);
  --v7-border: rgba(142, 182, 255, 0.2);
  --v7-cyan: #38e8ff;
  --v7-mint: #2ff5b2;
  --v7-gold: #ffd45e;
  --v7-violet: #9e7bff;
  --v7-rose: #ff5e7e;
  --v7-muted: #93a8cf;
}

.modal,
.v6-modal,
.p5-modal {
  background:
    radial-gradient(circle at 18% 0%, rgba(56, 232, 255, 0.14), transparent 42%),
    radial-gradient(circle at 86% 6%, rgba(158, 123, 255, 0.18), transparent 44%),
    #050814 !important;
  backdrop-filter: blur(22px) !important;
  -webkit-backdrop-filter: blur(22px) !important;
}

.modal-header {
  font-size: 23px !important;
  font-weight: 900 !important;
  letter-spacing: -0.2px;
  color: #f5f8ff !important;
}

.modal-sub {
  color: var(--v7-muted) !important;
  font-size: 12px !important;
  line-height: 1.45 !important;
}

.card,
.v6-box,
.p5-card {
  background: linear-gradient(155deg, rgba(20, 30, 58, 0.9), rgba(10, 15, 32, 0.92)) !important;
  border: 1px solid var(--v7-border) !important;
  border-radius: 18px !important;
  box-shadow: 0 12px 28px rgba(0, 0, 0, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
}

/* Новое меню v7 */
#v6-menu-root {
  max-width: 396px !important;
  gap: 11px !important;
}
.v7-hero {
  background:
    radial-gradient(circle at 90% 10%, rgba(56, 232, 255, 0.18), transparent 48%),
    linear-gradient(145deg, rgba(24, 36, 74, 0.95), rgba(10, 15, 34, 0.96));
  border: 1px solid rgba(142, 182, 255, 0.28);
  border-radius: 22px;
  padding: 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  box-shadow: 0 14px 34px rgba(0, 0, 0, 0.38);
}
.v7-hero-actions {
  display: flex;
  align-items: center;
  gap: 6px;
}
.v7-chip-btn {
  border: 1px solid rgba(142, 182, 255, 0.28);
  background: rgba(255, 255, 255, 0.07);
  color: #f4f8ff;
  border-radius: 13px;
  padding: 8px 10px;
  font-size: 12px;
  font-weight: 800;
  pointer-events: auto;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.v7-chip-btn.gold {
  border-color: rgba(255, 212, 94, 0.45);
  background: rgba(255, 212, 94, 0.14);
  color: var(--v7-gold);
}
.v7-games {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 9px;
}
.v7-game {
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 18px;
  padding: 13px 12px;
  color: #fff;
  text-align: left;
  display: flex;
  flex-direction: column;
  gap: 3px;
  pointer-events: auto;
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.28);
}
.v7-game.g-run { background: linear-gradient(140deg, #1d57c2, #0d2658); }
.v7-game.g-crash { background: linear-gradient(140deg, #0d7a5f, #072f28); }
.v7-game.g-tower { background: linear-gradient(140deg, #6238ba, #261452); }
.v7-game.g-arena { background: linear-gradient(140deg, #ad2e4e, #3f101e); }
.v7-game .g-ic { font-size: 24px; line-height: 1.1; }
.v7-game .g-nm { font-size: 15px; font-weight: 900; }
.v7-game .g-ds { font-size: 11px; color: rgba(255, 255, 255, 0.78); }

/* Живые аватарки с орбитой и бликом-морганием */
.ava {
  overflow: visible !important;
  border: 1.5px solid rgba(255, 255, 255, 0.28) !important;
  box-shadow: 0 0 14px rgba(56, 232, 255, 0.28) !important;
}
.ava::after {
  content: "";
  position: absolute;
  inset: -4px;
  border-radius: 50%;
  border: 1.5px dashed rgba(255, 255, 255, 0.34);
  animation: v7Orbit 7s linear infinite;
  pointer-events: none;
}
.ava .em {
  display: inline-block !important;
  transform-origin: 50% 60%;
  animation: v7Alive 2.4s ease-in-out infinite, v7Blink 4.6s ease-in-out infinite !important;
}
.av-fire .em { animation: v7Flame 0.9s ease-in-out infinite alternate !important; }
.av-rocket .em { animation: v7Rocket 1.6s ease-in-out infinite !important; }
.av-crown .em,
.av-star .em,
.av-gem .em { animation: v7Spark 2.2s ease-in-out infinite, v7Blink 3.8s ease-in-out infinite !important; }
@keyframes v7Orbit {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
@keyframes v7Alive {
  0%, 100% { transform: translateY(0) rotate(-4deg) scale(1); }
  50% { transform: translateY(-3px) rotate(4deg) scale(1.1); }
}
@keyframes v7Blink {
  0%, 44%, 52%, 100% { filter: brightness(1); transform: scaleY(1); }
  48% { filter: brightness(1.35); transform: scaleY(0.84); }
}
@keyframes v7Flame {
  from { transform: scale(0.95) rotate(-5deg); filter: brightness(1); }
  to { transform: scale(1.14) rotate(5deg); filter: brightness(1.35); }
}
@keyframes v7Rocket {
  0%, 100% { transform: translate(0, 1px) rotate(-6deg); }
  50% { transform: translate(2px, -3px) rotate(4deg); }
}
@keyframes v7Spark {
  0%, 100% { transform: scale(1) rotate(0deg); filter: drop-shadow(0 0 3px rgba(255, 212, 94, 0.5)); }
  50% { transform: scale(1.13) rotate(6deg); filter: drop-shadow(0 0 8px rgba(255, 212, 94, 0.95)); }
}

/* Плавная лента кейсов */
.v7-reel-wrap {
  position: relative;
  width: 100%;
  height: 102px;
  overflow: hidden;
  border-radius: 16px;
  background: radial-gradient(circle at 50% 50%, rgba(46, 66, 128, 0.35), #060916 75%);
  border: 1px solid rgba(158, 123, 255, 0.45);
  box-shadow: inset 0 0 24px rgba(0, 0, 0, 0.55);
}
.v7-reel-wrap::before,
.v7-reel-wrap::after {
  content: "";
  position: absolute;
  top: 0;
  bottom: 0;
  width: 34px;
  z-index: 4;
  pointer-events: none;
}
.v7-reel-wrap::before { left: 0; background: linear-gradient(90deg, #060916, transparent); }
.v7-reel-wrap::after { right: 0; background: linear-gradient(270deg, #060916, transparent); }
.v7-reel-pin {
  position: absolute;
  top: 0;
  bottom: 0;
  left: 50%;
  width: 3px;
  margin-left: -1.5px;
  background: linear-gradient(180deg, #ffe285, #f59e0b, #ffe285);
  box-shadow: 0 0 14px rgba(255, 212, 94, 0.9);
  z-index: 5;
}
.v7-reel-track {
  display: flex;
  align-items: center;
  height: 100%;
  gap: 8px;
  padding: 0 8px;
  will-change: transform;
}
.v7-reel-cell {
  flex: 0 0 78px;
  height: 78px;
  border-radius: 14px;
  background: linear-gradient(155deg, rgba(30, 44, 84, 0.95), rgba(14, 20, 42, 0.96));
  border: 1px solid rgba(255, 255, 255, 0.14);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 3px;
  font-weight: 900;
  font-size: 12px;
  color: #f8fbff;
}
.v7-reel-cell.hi {
  border-color: rgba(255, 212, 94, 0.7);
  background: linear-gradient(155deg, rgba(96, 66, 18, 0.92), rgba(40, 26, 8, 0.95));
  color: #ffe285;
}

/* Круг апгрейда: строго одна стрелка + анимированный подарок */
#v6-upg-needle {
  display: none !important;
}
.v7-wheel-wrap {
  position: relative;
  width: 226px;
  height: 226px;
  margin: 6px auto;
}
.v7-wheel-ring {
  width: 226px;
  height: 226px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 0 34px rgba(47, 245, 178, 0.24), inset 0 0 22px rgba(0, 0, 0, 0.55);
  border: 2px solid rgba(255, 255, 255, 0.14);
  transition: background 0.18s ease;
}
.v7-wheel-core {
  width: 158px;
  height: 158px;
  border-radius: 50%;
  background: radial-gradient(circle at 50% 30%, #152142, #070b18 75%);
  border: 1px solid rgba(142, 182, 255, 0.25);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 8px;
}
.v7-gift-float {
  font-size: 36px;
  display: inline-block;
  animation: v7GiftFloat 2s ease-in-out infinite;
  filter: drop-shadow(0 6px 12px rgba(47, 245, 178, 0.35));
}
@keyframes v7GiftFloat {
  0%, 100% { transform: translateY(0) scale(1) rotate(-4deg); }
  50% { transform: translateY(-5px) scale(1.1) rotate(4deg); }
}
.v7-single-pointer {
  position: absolute;
  inset: 0;
  pointer-events: none;
  will-change: transform;
  transition: transform 4.1s cubic-bezier(0.09, 0.9, 0.14, 1);
}
.v7-single-pointer::before {
  content: "";
  position: absolute;
  top: -10px;
  left: 50%;
  transform: translateX(-50%);
  border-left: 10px solid transparent;
  border-right: 10px solid transparent;
  border-top: 19px solid #ffd45e;
  filter: drop-shadow(0 0 10px rgba(255, 212, 94, 0.95));
}

/* Подиум Лидеров */
.v7-podium {
  width: 100%;
  max-width: 380px;
  display: grid;
  grid-template-columns: 1fr 1.08fr 1fr;
  gap: 7px;
  align-items: end;
  margin-bottom: 10px;
}
.v7-pod-card {
  background: linear-gradient(160deg, rgba(24, 36, 70, 0.94), rgba(10, 15, 32, 0.96));
  border: 1px solid rgba(142, 182, 255, 0.25);
  border-radius: 16px;
  padding: 10px 6px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}
.v7-pod-card.p1 {
  border-color: rgba(255, 212, 94, 0.65);
  padding-top: 14px;
  padding-bottom: 14px;
  box-shadow: 0 0 24px rgba(255, 212, 94, 0.16);
}

/* Переключатели и ползунки настроек */
.v7-toggle {
  width: 48px;
  height: 28px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  background: rgba(255, 255, 255, 0.12);
  position: relative;
  padding: 0;
  pointer-events: auto;
  transition: background 0.2s ease;
}
.v7-toggle::after {
  content: "";
  position: absolute;
  top: 3px;
  left: 3px;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #fff;
  transition: transform 0.2s ease;
}
.v7-toggle.on {
  background: linear-gradient(135deg, #2ff5b2, #38e8ff);
  border-color: transparent;
}
.v7-toggle.on::after {
  transform: translateX(20px);
}
.v7-range {
  width: 100%;
  accent-color: #38e8ff;
  pointer-events: auto;
}

@media (prefers-reduced-motion: reduce) {
  .ava::after,
  .ava .em,
  .v7-gift-float {
    animation: none !important;
  }
}
/* @V700:CSS:END */"""

V700_JS = r"""/* @V700:JS:START */
(() => {
  "use strict";
  if (window.__v700Loaded) return;
  window.__v700Loaded = 1;

  const PREF_KEY = "mishkaPrefsV7";
  const CASE_TABLES = {
    basic: {
      name: "Снежный кейс",
      icon: "❄️",
      price: 25,
      odds: [[0, 48], [5, 28], [10, 12], [20, 6], [40, 3], [100, 2], [300, 0.7], [1000, 0.3]]
    },
    rare: {
      name: "Неоновый кейс",
      icon: "💎",
      price: 100,
      odds: [[0, 52], [25, 25], [50, 10], [100, 6], [200, 4], [400, 2], [1000, 0.8], [2500, 0.2]]
    },
    legend: {
      name: "Легендарный кейс",
      icon: "👑",
      price: 500,
      odds: [[0, 55], [100, 22], [250, 10], [500, 6], [1000, 4], [2000, 2], [5000, 0.8], [15000, 0.2]]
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

  function loadPrefs() {
    let p = {};
    try { p = JSON.parse(localStorage.getItem(PREF_KEY) || "{}"); } catch (_) {}
    return {
      hideNick: Boolean(p.hideNick),
      hideBal: Boolean(p.hideBal || localStorage.getItem("m260HideBal") === "1"),
      musicVol: Math.max(0, Math.min(100, Number.isFinite(Number(p.musicVol)) ? Number(p.musicVol) : 75)),
      sfxVol: Math.max(0, Math.min(100, Number.isFinite(Number(p.sfxVol)) ? Number(p.sfxVol) : 60))
    };
  }

  let prefs = loadPrefs();

  function savePrefs() {
    try {
      localStorage.setItem(PREF_KEY, JSON.stringify(prefs));
      localStorage.setItem("m260HideBal", prefs.hideBal ? "1" : "0");
    } catch (_) {}
  }

  function applyVolumes() {
    if (window.A500 && window.A500.prefs) {
      window.A500.prefs.volume = prefs.sfxVol / 100;
      window.A500.prefs.sfx = prefs.sfxVol > 0;
      window.A500.prefs.music = prefs.musicVol > 0;
    }
    const ac = window.__AC67;
    if (ac && ac.destination && typeof ac.createGain === "function") {
      try {
        if (!window.__v7GainHooked && ac._nodes) {
          window.__v7GainHooked = 1;
        }
      } catch (_) {}
    }
    if (typeof sound !== "undefined") {
      sound.on = prefs.sfxVol > 0 || prefs.musicVol > 0;
    }
  }

  applyVolumes();

  function getInitData() {
    if (window.tg && window.tg.initData) return window.tg.initData;
    try {
      const q = new URLSearchParams((location.hash || "").replace(/^#/, ""));
      return q.get("tgWebAppData") || "";
    } catch (_) {
      return "";
    }
  }

  function pushPrivacySync() {
    const idata = getInitData();
    if (!idata) return;
    apiPost("/api/sync", {
      initData: idata,
      best: (state && state.best) || 0,
      avatar: (state && state.avatar) || "snow",
      hideNick: prefs.hideNick,
      hideBal: prefs.hideBal
    });
  }

  function setStarsImmediate(val) {
    if (val == null || Number.isNaN(Number(val))) return;
    state.stars = Math.max(0, Math.floor(Number(val)));
    saveState();
    updateHUD();
  }

  function openV7Modal(id, title, sub) {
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

  /* 1. КЕЙСЫ: моментальное списание звёзд и сверхплавная лента */
  let caseBusy = false;
  window.openCases500 = function (tier) {
    if (caseBusy) return;
    sfx("click");
    const body = openV7Modal("v7-cases", "📦 Кейсы", "Нажми на кейс, изучи состав и шансы, затем крути ленту.");
    if (!tier || !CASE_TABLES[tier]) {
      body.innerHTML = Object.keys(CASE_TABLES).map((tid) => {
        const t = CASE_TABLES[tid];
        const maxPrize = t.odds[t.odds.length - 1][0];
        return (
          '<div class="v6-box" style="cursor:pointer" onclick="openCases500(\'' + tid + '\')">' +
            '<div class="v6-between">' +
              '<div style="display:flex;align-items:center;gap:12px">' +
                '<span style="font-size:32px">' + t.icon + '</span>' +
                '<div>' +
                  '<div style="font-size:16px;font-weight:900">' + t.name + '</div>' +
                  '<div style="font-size:11px;color:#93a8cf">Главный приз: до ' + maxPrize + ' ⭐</div>' +
                '</div>' +
              '</div>' +
              '<span class="v6-badge">' + t.price + ' ⭐</span>' +
            '</div>' +
          '</div>'
        );
      }).join("");
      return;
    }
    const t = CASE_TABLES[tier];
    const preview = t.odds.concat(t.odds).slice(0, 12);
    body.innerHTML =
      '<div class="v6-box">' +
        '<div class="v6-between">' +
          '<button class="v6-act dark" style="width:auto;padding:6px 11px;font-size:12px" onclick="openCases500()">← Кейсы</button>' +
          '<b>' + t.icon + " " + t.name + '</b>' +
          '<span class="v6-badge">' + t.price + ' ⭐</span>' +
        '</div>' +
        '<div class="v7-reel-wrap">' +
          '<div class="v7-reel-pin"></div>' +
          '<div id="v7-reel-track" class="v7-reel-track">' +
            preview.map((o) =>
              '<div class="v7-reel-cell' + (o[0] >= t.price * 2 ? " hi" : "") + '">' +
                '<span style="font-size:16px">' + (o[0] > 0 ? "⭐" : "❄️") + '</span>' +
                '<span>' + (o[0] > 0 ? o[0] : "Пусто") + '</span>' +
              '</div>'
            ).join("") +
          '</div>' +
        '</div>' +
        '<button id="v7-case-btn" class="v6-act violet" onclick="spinCaseV7(\'' + tier + '\')">Открыть за ' + t.price + ' ⭐</button>' +
        '<div id="v7-case-res" style="text-align:center;font-weight:900;font-size:14px"></div>' +
      '</div>' +
      '<div class="v6-box">' +
        '<div style="font-size:13px;font-weight:900">Награды и шансы выпадения</div>' +
        '<div class="v6-odds-grid">' +
          t.odds.map((o) =>
            '<div class="v6-odd"><span>' + (o[0] > 0 ? "⭐ " + o[0] : "Пусто") + '</span><span style="color:#ffd45e">' + o[1] + '%</span></div>'
          ).join("") +
        '</div>' +
      '</div>';
  };

  window.spinCaseV7 = async function (tier) {
    if (caseBusy) return;
    const t = CASE_TABLES[tier];
    if (!t) return;
    if ((state.stars || 0) < t.price) {
      toast("Не хватает звёзд", true);
      return;
    }
    caseBusy = true;
    const prevStars = Number(state.stars || 0);
    setStarsImmediate(prevStars - t.price);
    const btn = document.getElementById("v7-case-btn");
    const out = document.getElementById("v7-case-res");
    if (btn) btn.disabled = true;
    if (out) { out.style.color = "#93a8cf"; out.textContent = "Открываем кейс…"; }

    const r = await apiPost("/api/case/open", { initData: getInitData(), tier });
    if (!r || !r.ok) {
      setStarsImmediate(prevStars);
      caseBusy = false;
      if (btn) btn.disabled = false;
      toast(r && r.error === "stars" ? "Не хватает звёзд" : "Сервер недоступен", true);
      return;
    }

    const strip = Array.isArray(r.strip) && r.strip.length ? r.strip : [r.win];
    const winIdx = Number.isInteger(r.winIdx) ? r.winIdx : 0;
    const track = document.getElementById("v7-reel-track");
    if (track) {
      track.style.transition = "none";
      track.style.transform = "translate3d(0,0,0)";
      track.innerHTML = strip.map((v) =>
        '<div class="v7-reel-cell' + (v >= t.price * 2 ? " hi" : "") + '">' +
          '<span style="font-size:16px">' + (v > 0 ? "⭐" : "❄️") + '</span>' +
          '<span>' + (v > 0 ? v : "Пусто") + '</span>' +
        '</div>'
      ).join("");
      const wrapW = track.parentElement ? track.parentElement.clientWidth : 320;
      const step = 86;
      const offset = -(winIdx * step + 39 - wrapW / 2);
      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          track.style.transition = "transform 4.2s cubic-bezier(0.08, 0.9, 0.14, 1)";
          track.style.transform = "translate3d(" + offset.toFixed(1) + "px,0,0)";
        });
      });
    }

    setTimeout(() => {
      setStarsImmediate(r.stars);
      if (out) {
        out.style.color = r.win > 0 ? "#2ff5b2" : "#ff8a9e";
        out.textContent = r.win > 0 ? "🎉 Выпало +" + r.win + " ⭐ — зачислено!" : "Пусто — повезёт в следующий раз";
      }
      if (r.win > 0) {
        sfx("win");
        haptic("success");
      }
      caseBusy = false;
      if (btn) btn.disabled = false;
    }, 4250);
  };

  /* 2. АПГРЕЙД: строго 1–100 звёзд, одна стрелка, анимированный подарок + инвентарь */
  let upgTab = "upg";
  let upgGiftId = GIFTS[0].id;
  let upgStake = 10;
  let upgBusy = false;

  function clampStake(raw) {
    const digits = String(raw || "").replace(/\D+/g, "");
    if (!digits) return 1;
    return Math.max(1, Math.min(100, parseInt(digits, 10)));
  }

  window.openUpgrade500 = function (tab) {
    if (tab) upgTab = tab;
    upgStake = clampStake(upgStake);
    sfx("click");
    const body = openV7Modal(
      "v7-upg",
      "⬆️ Апгрейд подарков",
      "Ставка строго от 1 до 100 звёзд. Выигранный подарок сразу попадает в инвентарь."
    );
    const inv = Array.isArray(state.inv) ? state.inv : [];
    const tabs =
      '<div class="v6-tabs">' +
        '<button class="v6-tab' + (upgTab === "upg" ? " on" : "") + '" onclick="openUpgrade500(\'upg\')">🎯 Апгрейд</button>' +
        '<button class="v6-tab' + (upgTab === "inv" ? " on" : "") + '" onclick="openUpgrade500(\'inv\')">🎒 Инвентарь (' + inv.length + ')</button>' +
      '</div>';

    if (upgTab === "inv") {
      if (!inv.length) {
        body.innerHTML = tabs + '<div class="v6-box" style="text-align:center;color:#93a8cf">Инвентарь пока пуст</div>';
        return;
      }
      body.innerHTML = tabs + inv.map((gid) => {
        const g = GIFTS.find((x) => x.id === String(gid)) || { id: String(gid), name: "Подарок", emoji: "🎁", price: 18 };
        return (
          '<div class="v6-box">' +
            '<div class="v6-between">' +
              '<div style="display:flex;align-items:center;gap:10px">' +
                '<span class="v7-gift-float" style="font-size:28px">' + g.emoji + '</span>' +
                '<div><b>' + g.name + '</b><div style="font-size:11px;color:#93a8cf">Продажа: ' + g.price + ' ⭐</div></div>' +
              '</div>' +
            '</div>' +
            '<div class="v6-grid2">' +
              '<button class="v6-act gold" style="padding:9px;font-size:12px" onclick="sellGiftV7(\'' + g.id + '\')">Продать +' + g.price + ' ⭐</button>' +
              '<button class="v6-act violet" style="padding:9px;font-size:12px" onclick="withdrawGiftV7(\'' + g.id + '\',\'' + g.name + '\')">Вывести</button>' +
            '</div>' +
          '</div>'
        );
      }).join("");
      return;
    }

    const g = GIFTS.find((x) => x.id === upgGiftId) || GIFTS[0];
    const chance = Math.min(95, Math.max(1, (upgStake / g.price) * 92));
    const deg = (chance / 100) * 360;
    const edgeDeg = Math.min(360, deg + 1.6);
    body.innerHTML =
      tabs +
      '<div class="v6-box">' +
        '<div class="v7-wheel-wrap">' +
          '<div id="v7-upg-ring" class="v7-wheel-ring" style="background:conic-gradient(#2ff5b2 0deg ' + deg.toFixed(2) + 'deg, #38e8ff ' + deg.toFixed(2) + 'deg ' + edgeDeg.toFixed(2) + 'deg, #16203d ' + edgeDeg.toFixed(2) + 'deg 360deg)">' +
            '<div class="v7-wheel-core">' +
              '<div class="v7-gift-float">' + g.emoji + '</div>' +
              '<div id="v7-upg-pct" style="font-size:21px;font-weight:900;color:#2ff5b2">' + chance.toFixed(1) + '%</div>' +
              '<div style="font-size:11px;color:#93a8cf">' + g.name + ' · ' + g.price + ' ⭐</div>' +
            '</div>' +
          '</div>' +
          '<div id="v7-upg-pointer" class="v7-single-pointer"></div>' +
        '</div>' +
        '<div class="v6-between" style="font-size:12px;color:#93a8cf">' +
          '<span>Ставка от 1 до 100 звёзд</span>' +
          '<span style="color:#ffd45e;font-weight:800">макс. 100 ⭐</span>' +
        '</div>' +
        '<input id="v7-upg-in" type="number" inputmode="numeric" min="1" max="100" value="' + upgStake + '" style="width:100%;padding:10px;border-radius:12px;border:1px solid #354c7c;background:#070c1d;color:#fff;font-size:18px;font-weight:900;text-align:center;pointer-events:auto">' +
        '<div class="v6-grid3">' +
          '<button class="v6-act dark" style="padding:8px;font-size:12px" onclick="setUpgStakeV7(1)">1 ⭐</button>' +
          '<button class="v6-act dark" style="padding:8px;font-size:12px" onclick="setUpgStakeV7(50)">50 ⭐</button>' +
          '<button class="v6-act dark" style="padding:8px;font-size:12px" onclick="setUpgStakeV7(100)">100 ⭐</button>' +
        '</div>' +
        '<button id="v7-upg-go" class="v6-act" onclick="rollUpgradeV7()">Крутить за ' + upgStake + ' ⭐</button>' +
        '<div id="v7-upg-res" style="text-align:center;font-weight:900;font-size:13px"></div>' +
      '</div>' +
      '<div class="p5-gift-grid">' +
        GIFTS.map((it) =>
          '<div class="p5-gift' + (it.id === upgGiftId ? " sel" : "") + '" onclick="pickUpgGiftV7(\'' + it.id + '\')">' +
            '<div class="v7-gift-float" style="font-size:26px">' + it.emoji + '</div>' +
            '<div style="font-size:12px;font-weight:800">' + it.name + '</div>' +
            '<div style="font-size:11px;color:#ffd45e">⭐ ' + it.price + '</div>' +
          '</div>'
        ).join("") +
      '</div>';

    const inp = document.getElementById("v7-upg-in");
    if (inp) {
      inp.addEventListener("input", () => {
        const clamped = clampStake(inp.value);
        if (String(clamped) !== inp.value) inp.value = String(clamped);
        upgStake = clamped;
        const ch = Math.min(95, Math.max(1, (upgStake / g.price) * 92));
        const d2 = (ch / 100) * 360;
        const e2 = Math.min(360, d2 + 1.6);
        const ring = document.getElementById("v7-upg-ring");
        const pct = document.getElementById("v7-upg-pct");
        const go = document.getElementById("v7-upg-go");
        if (ring) {
          ring.style.background =
            "conic-gradient(#2ff5b2 0deg " + d2.toFixed(2) + "deg, #38e8ff " +
            d2.toFixed(2) + "deg " + e2.toFixed(2) + "deg, #16203d " + e2.toFixed(2) + "deg 360deg)";
        }
        if (pct) pct.textContent = ch.toFixed(1) + "%";
        if (go) go.textContent = "Крутить за " + upgStake + " ⭐";
      });
    }
  };

  window.setUpgStakeV7 = function (n) {
    if (upgBusy) return;
    upgStake = clampStake(n);
    openUpgrade500("upg");
  };
  window.pickUpgGiftV7 = function (gid) {
    if (upgBusy) return;
    upgGiftId = gid;
    openUpgrade500("upg");
  };

  window.rollUpgradeV7 = async function () {
    if (upgBusy) return;
    upgStake = clampStake(upgStake);
    if ((state.stars || 0) < upgStake) {
      toast("Не хватает звёзд", true);
      return;
    }
    upgBusy = true;
    const prevStars = Number(state.stars || 0);
    setStarsImmediate(prevStars - upgStake);
    const go = document.getElementById("v7-upg-go");
    const out = document.getElementById("v7-upg-res");
    if (go) go.disabled = true;

    const r = await apiPost("/api/upgrade/roll", { initData: getInitData(), stake: upgStake, gift_id: upgGiftId });
    if (!r || !r.ok) {
      setStarsImmediate(prevStars);
      upgBusy = false;
      if (go) go.disabled = false;
      toast(r && r.error === "stars" ? "Не хватает звёзд" : "Сервер недоступен", true);
      return;
    }

    const ch = Number(r.chance || 10);
    const zone = (ch / 100) * 360;
    const stopAngle = r.win
      ? 2 + Math.random() * Math.max(1, zone - 4)
      : Math.min(358, zone + 4 + Math.random() * Math.max(1, 352 - zone));
    const ptr = document.getElementById("v7-upg-pointer");
    if (ptr) {
      ptr.style.transition = "none";
      ptr.style.transform = "rotate(0deg)";
      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          ptr.style.transition = "transform 4.1s cubic-bezier(0.09, 0.9, 0.14, 1)";
          ptr.style.transform = "rotate(" + (1800 + stopAngle).toFixed(1) + "deg)";
        });
      });
    }

    setTimeout(() => {
      setStarsImmediate(r.stars);
      if (r.win) {
        state.inv = Array.isArray(state.inv) ? state.inv : [];
        state.inv.push(String(r.gift.id));
        saveState();
        updateHUD();
        if (out) {
          out.style.color = "#2ff5b2";
          out.textContent = "🎉 " + r.gift.emoji + " " + r.gift.name + " уже в Инвентаре!";
        }
        sfx("win");
        haptic("success");
      } else if (out) {
        out.style.color = "#ff8a9e";
        out.textContent = "Не попало в зелёный сектор — попробуй снова";
      }
      upgBusy = false;
      if (go) go.disabled = false;
      const tab = document.querySelector("#v7-upg .v6-tab:nth-child(2)");
      if (tab) tab.textContent = "🎒 Инвентарь (" + (state.inv || []).length + ")";
    }, 4150);
  };

  window.sellGiftV7 = async function (gid) {
    const r = await apiPost("/api/inv/sell", { initData: getInitData(), gift_id: gid });
    if (r && r.ok) {
      state.inv = Array.isArray(r.inv) ? r.inv : [];
      setStarsImmediate(r.stars);
      toast("💰 Продано за +" + r.sold + " ⭐");
      openUpgrade500("inv");
    } else {
      toast("Не удалось продать подарок", true);
    }
  };

  window.withdrawGiftV7 = async function (gid, name) {
    const r = await apiPost("/api/request", { initData: getInitData(), req: { type: "gift", id: gid, gift: name } });
    if (r && r.ok) {
      const idx = (state.inv || []).indexOf(gid);
      if (idx >= 0) state.inv.splice(idx, 1);
      saveState();
      updateHUD();
      toast("🎁 Заявка на вывод подарка отправлена");
      openUpgrade500("inv");
    } else {
      toast("Не удалось оформить вывод", true);
    }
  };

  /* 3. MISHKA PASS: раздельно Бесплатно и Платно (Royal) + статус «Все награды забраны» */
  let passTrack = "free";
  let passState = null;

  function renderPassV7() {
    const body = document.getElementById("v7-pass-body");
    if (!body || !passState) return;
    const r = passState;
    const levels = r.levels || [];
    const freeDoneAll = levels.length > 0 && levels.every((lv) => (r.claimFree || []).includes(lv.lvl));
    const royalDoneAll = levels.length > 0 && levels.every((lv) => (r.claimRoyal || []).includes(lv.lvl));
    const allClaimed = freeDoneAll && (!r.royal || royalDoneAll);
    const pct = Math.min(100, Math.round((Number(r.xp || 0) / Math.max(1, Number(r.maxXp || 1))) * 100));

    body.innerHTML =
      '<div class="v6-box">' +
        '<div class="v6-between"><b>Уровень ' + r.curLvl + " из " + levels.length + '</b><span class="v6-badge">' + r.xp + " / " + r.maxXp + ' XP</span></div>' +
        '<div class="v6-progress"><i style="width:' + pct + '%"></i></div>' +
        (allClaimed
          ? '<div class="v6-badge" style="text-align:center;color:#2ff5b2;border-color:rgba(47,245,178,0.45)">✅ Все награды забраны</div>'
          : '<button class="v6-act" onclick="claimAllPassV7()">Забрать все доступные награды</button>') +
        (r.royal
          ? '<div class="v6-badge" style="text-align:center;color:#ffd45e;border-color:rgba(255,212,94,0.45)">👑 Платная дорожка Royal активна</div>'
          : '<button class="v6-act gold" onclick="buyPass500()">Купить платный Royal за ' + r.price + ' ⭐</button>') +
      '</div>' +
      '<div class="v6-tabs">' +
        '<button class="v6-tab' + (passTrack === "free" ? " on" : "") + '" onclick="switchPassTrackV7(\'free\')">🎁 Бесплатно</button>' +
        '<button class="v6-tab' + (passTrack === "royal" ? " on" : "") + '" onclick="switchPassTrackV7(\'royal\')">👑 Платно (Royal)</button>' +
      '</div>' +
      levels.map((lv) => {
        const rew = passTrack === "free" ? lv.free : lv.royal;
        const done = (passTrack === "free" ? (r.claimFree || []) : (r.claimRoyal || [])).includes(lv.lvl);
        const unlocked = r.curLvl >= lv.lvl && (passTrack === "free" || r.royal);
        return (
          '<div class="v6-box" style="padding:10px 12px">' +
            '<div class="v6-between">' +
              '<div>' +
                '<b>Уровень ' + lv.lvl + '</b>' +
                '<div style="font-size:12px;color:' + (passTrack === "royal" ? "#ffd45e" : "#8eeeff") + '">' + rew.label + '</div>' +
              '</div>' +
              (done
                ? '<span class="v6-badge" style="color:#2ff5b2;border-color:rgba(47,245,178,0.45)">Забрано ✓</span>'
                : (unlocked
                  ? '<button class="v6-act gold" style="width:auto;padding:8px 12px;font-size:12px" onclick="claimTrackLvlV7(' + lv.lvl + ',\'' + passTrack + '\')">Забрать</button>'
                  : '<span class="v6-badge" style="color:#93a8cf">' + (passTrack === "royal" && !r.royal ? "Нужен Royal" : "Закрыто") + '</span>')) +
            '</div>' +
          '</div>'
        );
      }).join("");
  }

  window.switchPassTrackV7 = function (tr) {
    passTrack = tr;
    renderPassV7();
  };

  window.openPass500 = async function () {
    sfx("click");
    const body = openV7Modal("v7-pass", "👑 Mishka Pass", "Бесплатные и платные награды разделены по вкладкам.");
    if (passState) renderPassV7();
    else body.innerHTML = '<div class="v6-box" style="text-align:center">Загружаю пропуск…</div>';
    const r = await apiPost("/api/pass/state", { initData: getInitData() });
    if (r && r.ok) {
      passState = r;
      renderPassV7();
    }
  };

  window.claimTrackLvlV7 = async function (lvl, track) {
    const r = await apiPost("/api/pass/claim", { initData: getInitData(), lvl, track });
    if (r && r.ok) {
      if (track === "free") passState.claimFree.push(lvl);
      else passState.claimRoyal.push(lvl);
      setStarsImmediate(r.stars);
      sfx("win");
      renderPassV7();
    }
  };

  window.claimAllPassV7 = async function () {
    const r = await apiPost("/api/pass/claim_all", { initData: getInitData() });
    if (r && r.ok) {
      setStarsImmediate(r.stars);
      const fresh = await apiPost("/api/pass/state", { initData: getInitData() });
      if (fresh && fresh.ok) passState = fresh;
      toast("👑 Забрано наград: " + r.count);
      renderPassV7();
    } else {
      toast("Все доступные награды уже забраны", true);
    }
  };

  /* 4. ЛИДЕРЫ: подиум ТОП-3 и современная таблица */
  window.openLeaderboard = async function () {
    sfx("click");
    const body = openV7Modal("v7-lb", "🏆 Лидеры сезона", "Учитываются режим стримера и скрытие баланса каждого игрока.");
    body.innerHTML = '<div class="v6-box" style="text-align:center">Загружаю рейтинг…</div>';
    const r = await apiGet("/api/leaderboard");
    if (!r || !r.ok || !Array.isArray(r.top)) {
      body.innerHTML = '<div class="v6-box" style="text-align:center;color:#ff8a9e">Сервер недоступен</div>';
      return;
    }
    const top = r.top;
    const podCard = (p, place, medal) => {
      if (!p) return "";
      return (
        '<div class="v7-pod-card' + (place === 1 ? " p1" : "") + '">' +
          '<div style="font-size:20px">' + medal + '</div>' +
          avaHTML(p.avatar || "snow", place === 1 ? 46 : 38) +
          '<div style="font-size:12px;font-weight:900;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + escH(p.name) + '</div>' +
          '<div style="font-size:10px;color:#93a8cf">Рекорд: ' + (p.best || 0) + '</div>' +
          '<div style="font-size:11px;font-weight:800;color:#ffd45e">⭐ ' + (p.wallet == null ? "•••" : p.wallet) + '</div>' +
        '</div>'
      );
    };
    body.innerHTML =
      '<div class="v6-box" style="padding:10px 12px">' +
        '<div class="v6-between" style="font-size:12px">' +
          '<span style="color:#2ff5b2;font-weight:800">🟢 Онлайн: ' + (r.online != null ? r.online : "—") + '</span>' +
          '<span style="color:#93a8cf;font-weight:800">Всего игроков: ' + (r.total != null ? r.total : top.length) + '</span>' +
        '</div>' +
      '</div>' +
      '<div class="v7-podium">' + podCard(top[1], 2, "🥈") + podCard(top[0], 1, "🥇") + podCard(top[2], 3, "🥉") + '</div>' +
      top.slice(3).map((p, idx) => {
        const isMe = String(p.id) === myUid();
        return (
          '<div class="v6-box" style="padding:10px 12px;margin-bottom:7px;border-color:' + (isMe ? "#ffd45e" : "rgba(142,182,255,0.16)") + '">' +
            '<div class="v6-between">' +
              '<div style="display:flex;align-items:center;gap:9px;min-width:0">' +
                '<span style="font-size:13px;font-weight:900;color:#93a8cf;width:22px">' + (idx + 4) + '</span>' +
                avaHTML(p.avatar || "snow", 30) +
                '<div style="min-width:0">' +
                  '<div style="font-size:13px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + (p.online ? "🟢 " : "") + escH(p.name) + (isMe ? " (ты)" : "") + '</div>' +
                  '<div style="font-size:10px;color:#93a8cf">Рекорд: ' + (p.best || 0) + '</div>' +
                '</div>' +
              '</div>' +
              '<span class="v6-badge" style="color:#ffd45e">⭐ ' + (p.wallet == null ? "•••" : p.wallet) + '</span>' +
            '</div>' +
          '</div>'
        );
      }).join("");
  };

  /* 5. РЕФЕРАЛЬНАЯ ПРОГРАММА */
  window.inviteFriend = async function () {
    sfx("click");
    const body = openV7Modal(
      "v7-ref",
      "🤝 Реферальная программа",
      "Приглашай друзей по личной ссылке и получай бонус сразу и 5% с их пополнений."
    );
    body.innerHTML = '<div class="v6-box" style="text-align:center">Загружаю статистику приглашений…</div>';
    const r = await apiPost("/api/ref/info", { initData: getInitData() });
    const link = (r && r.link) || ("https://t.me" + BOT_USERNAME + "?start=" + myUid());
    const count = (r && r.count) || 0;
    const earned = (r && r.earned) || 0;
    const joinB = (r && r.joinBonus) || 10;
    const newB = (r && r.newbieBonus) || 5;
    const pct = (r && r.percent) || 5;
    const friends = (r && Array.isArray(r.friends)) ? r.friends : [];

    body.innerHTML =
      '<div class="v6-grid2" style="width:100%;max-width:380px;margin-bottom:10px">' +
        '<div class="v6-box" style="margin:0"><span style="font-size:11px;color:#93a8cf">Приглашено друзей</span><b style="font-size:20px;color:#38e8ff">' + count + '</b></div>' +
        '<div class="v6-box" style="margin:0"><span style="font-size:11px;color:#93a8cf">Заработано</span><b style="font-size:20px;color:#ffd45e">' + earned + ' ⭐</b></div>' +
      '</div>' +
      '<div class="v6-box">' +
        '<div style="font-size:12px;color:#dbeafe;line-height:1.5">' +
          '• Тебе: <b>+' + joinB + ' ⭐</b> за каждого нового друга<br>' +
          '• Другу: <b>+' + newB + ' ⭐</b> при первом запуске<br>' +
          '• Пассивно: <b>' + pct + '%</b> со всех его пополнений и Royal Pass' +
        '</div>' +
        '<input id="v7-ref-in" readonly value="' + escH(link) + '" style="width:100%;padding:9px;border-radius:11px;border:1px solid #354c7c;background:#070c1d;color:#8eeeff;font-size:12px;pointer-events:auto">' +
        '<div class="v6-grid2">' +
          '<button class="v6-act dark" style="font-size:12px" onclick="copyRefV7()">Скопировать</button>' +
          '<button class="v6-act" style="font-size:12px" onclick="shareRefV7()">Отправить в TG</button>' +
        '</div>' +
      '</div>' +
      '<div class="v6-box">' +
        '<div style="font-size:13px;font-weight:900">Приглашённые друзья (' + friends.length + ')</div>' +
        (friends.length
          ? friends.map((f) =>
              '<div class="v6-between" style="padding:4px 0">' +
                '<div style="display:flex;align-items:center;gap:8px">' + avaHTML(f.avatar || "snow", 28) + '<b>' + escH(f.name || "Игрок") + '</b></div>' +
                '<span class="v6-badge">Ур. ' + (f.lvl || 1) + '</span>' +
              '</div>'
            ).join("")
          : '<div style="font-size:12px;color:#93a8cf">Пока никого — отправь ссылку первым друзьям</div>') +
      '</div>';
  };

  window.copyRefV7 = function () {
    const inp = document.getElementById("v7-ref-in");
    if (!inp) return;
    try {
      navigator.clipboard.writeText(inp.value);
      toast("📋 Ссылка скопирована");
    } catch (_) {
      inp.select();
      toast("Выдели и скопируй ссылку");
    }
  };

  window.shareRefV7 = function () {
    const inp = document.getElementById("v7-ref-in");
    const link = inp ? inp.value : ("https://t.me" + BOT_USERNAME + "?start=" + myUid());
    const txt = "Заходи в Mishka Club — бонус +5 ⭐ на старт!";
    try {
      tg.openTelegramLink("https://t.me" + encodeURIComponent(link) + "&text=" + encodeURIComponent(txt));
    } catch (_) {}
  };

  /* 6. НАСТРОЙКИ */
  window.openSettingsV7 = function () {
    sfx("click");
    const body = openV7Modal(
      "v7-settings",
      "⚙️ Настройки",
      "Режим стримера и скрытие баланса сразу сохраняются на сервере и видны всем игрокам."
    );
    body.innerHTML =
      '<div class="v6-box">' +
        '<div class="v6-between">' +
          '<div><b>🎥 Режим стримера</b><div style="font-size:11px;color:#93a8cf">Скрывает твой ник для всех как «Стример»</div></div>' +
          '<button id="v7-tg-nick" class="v7-toggle' + (prefs.hideNick ? " on" : "") + '" onclick="toggleNickV7()"></button>' +
        '</div>' +
      '</div>' +
      '<div class="v6-box">' +
        '<div class="v6-between">' +
          '<div><b>👁 Скрытие баланса</b><div style="font-size:11px;color:#93a8cf">Показывает ••• вместо звёзд у тебя и в Лидерах</div></div>' +
          '<button id="v7-tg-bal" class="v7-toggle' + (prefs.hideBal ? " on" : "") + '" onclick="toggleBalV7()"></button>' +
        '</div>' +
      '</div>' +
      '<div class="v6-box">' +
        '<div class="v6-between"><b>🎵 Музыка в меню</b><span id="v7-mvol-lbl" class="v6-badge">' + prefs.musicVol + '%</span></div>' +
        '<input class="v7-range" type="range" min="0" max="100" value="' + prefs.musicVol + '" oninput="setMusicVolV7(this.value)">' +
      '</div>' +
      '<div class="v6-box">' +
        '<div class="v6-between"><b>🔊 Звуки вне меню</b><span id="v7-svol-lbl" class="v6-badge">' + prefs.sfxVol + '%</span></div>' +
        '<input class="v7-range" type="range" min="0" max="100" value="' + prefs.sfxVol + '" oninput="setSfxVolV7(this.value)">' +
      '</div>';
  };

  window.toggleNickV7 = function () {
    prefs.hideNick = !prefs.hideNick;
    savePrefs();
    pushPrivacySync();
    const el = document.getElementById("v7-tg-nick");
    if (el) el.classList.toggle("on", prefs.hideNick);
    toast(prefs.hideNick ? "🎥 Режим стримера включён для всех" : "Ник снова виден всем");
  };

  window.toggleBalV7 = function () {
    prefs.hideBal = !prefs.hideBal;
    savePrefs();
    pushPrivacySync();
    const el = document.getElementById("v7-tg-bal");
    if (el) el.classList.toggle("on", prefs.hideBal);
    updateHUD();
    toast(prefs.hideBal ? "👁 Баланс скрыт для всех (•••)" : "Баланс снова открыт");
  };

  window.setMusicVolV7 = function (val) {
    prefs.musicVol = Math.max(0, Math.min(100, parseInt(val, 10) || 0));
    savePrefs();
    applyVolumes();
    const lbl = document.getElementById("v7-mvol-lbl");
    if (lbl) lbl.textContent = prefs.musicVol + "%";
  };

  window.setSfxVolV7 = function (val) {
    prefs.sfxVol = Math.max(0, Math.min(100, parseInt(val, 10) || 0));
    savePrefs();
    applyVolumes();
    const lbl = document.getElementById("v7-svol-lbl");
    if (lbl) lbl.textContent = prefs.sfxVol + "%";
  };

  /* 7. ОБНОВЛЁННОЕ МЕНЮ v7 */
  function renderMenuV7() {
    const menu = document.getElementById("menu");
    if (!menu) return;
    let root = document.getElementById("v6-menu-root");
    if (!root) {
      root = document.createElement("div");
      root.id = "v6-menu-root";
      menu.prepend(root);
    }
    const invLen = (state && Array.isArray(state.inv)) ? state.inv.length : 0;
    const adm = (typeof isAdmin === "function" && isAdmin())
      ? '<button class="v6-act gold" onclick="renderAdmin()">🔔 Заявки игроков (админ)</button>'
      : "";
    root.innerHTML =
      '<div class="v7-hero">' +
        '<div style="display:flex;align-items:center;gap:10px;min-width:0">' +
          avaHTML((state && state.avatar) || "snow", 44) +
          '<div>' +
            '<div style="font-size:17px;font-weight:900">' + (prefs.hideNick ? "Стример" : "Mishka Club") + '</div>' +
            '<div style="font-size:11px;color:#93a8cf">Рекорд: ' + Math.floor((state && state.best) || 0) + '</div>' +
          '</div>' +
        '</div>' +
        '<div class="v7-hero-actions">' +
          '<button class="v7-chip-btn gold" onclick="openUpgrade500(\'inv\')">🎒 ' + invLen + '</button>' +
          '<button class="v7-chip-btn" onclick="openSettingsV7()">⚙️</button>' +
        '</div>' +
      '</div>' +
      '<div class="v7-games">' +
        '<button class="v7-game g-run" onclick="startRunner()"><span class="g-ic">🏂</span><span class="g-nm">Раннер 3D</span><span class="g-ds">Зимние трассы</span></button>' +
        '<button class="v7-game g-crash" onclick="openCrash()"><span class="g-ic">🚀</span><span class="g-nm">Краш</span><span class="g-ds">Успей забрать икс</span></button>' +
        '<button class="v7-game g-tower" onclick="openTower()"><span class="g-ic">🏰</span><span class="g-nm">Башня</span><span class="g-ds">9 этажей призов</span></button>' +
        '<button class="v7-game g-arena" onclick="openArena()"><span class="g-ic">🏟</span><span class="g-nm">Арена</span><span class="g-ds">Общий банк</span></button>' +
      '</div>' +
      '<div class="v6-grid3">' +
        '<button class="v6-tile center" onclick="openCases500()"><span class="ic">📦</span><span class="nm">Кейсы</span></button>' +
        '<button class="v6-tile center" onclick="openUpgrade500(\'upg\')"><span class="ic">⬆️</span><span class="nm">Апгрейд</span></button>' +
        '<button class="v6-tile center" onclick="openDiceV6()"><span class="ic">🎲</span><span class="nm">Кости ×2</span></button>' +
      '</div>' +
      '<button class="v6-pass-banner" onclick="openPass500()">' +
        '<div style="text-align:left">' +
          '<div style="font-size:15px;font-weight:900">👑 Mishka Pass</div>' +
          '<div style="font-size:11px;color:#ffe6a3">Бесплатные и Royal награды</div>' +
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
      '<div class="v6-grid2">' +
        '<button class="v6-act dark" style="padding:10px;font-size:12px" onclick="inviteFriend()">🤝 Рефералы (+10 ⭐)</button>' +
        '<button class="v6-act dark" style="padding:10px;font-size:12px" onclick="openSettingsV7()">⚙️ Настройки</button>' +
      '</div>' +
      adm;
  }

  renderMenuV7();
  const prevUpdate = window.updateHUD;
  window.updateHUD = function () {
    const out = typeof prevUpdate === "function" ? prevUpdate.apply(this, arguments) : undefined;
    renderMenuV7();
    return out;
  };
})();
/* @V700:JS:END */"""


def patch_index(html: str) -> list[str]:
    changes: list[str] = []
    html = re.sub(
        r"\n*/\* @V700:CSS:START \*/.*?/\* @V700:CSS:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )
    html = re.sub(
        r"\n*/\* @V700:JS:START \*/.*?/\* @V700:JS:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )
    js_fixed = (
        V700_JS
        .replace('"https://t.me" + BOT_USERNAME', '"https://t.me" + BOT_USERNAME')
        .replace('"https://t.me" + encodeURIComponent', '"https://t.me" + encodeURIComponent')
    )
    if "/* @V600:CSS:END */" in html:
        html = html.replace(
            "/* @V600:CSS:END */",
            f"/* @V600:CSS:END */\n{V700_CSS}",
            1,
        )
        changes.append("добавлены стили v700")
    if "/* @V600:JS:END */" in html:
        html = html.replace(
            "/* @V600:JS:END */",
            f"/* @V600:JS:END */\n{js_fixed}",
            1,
        )
        changes.append("подключена логика v700")
    INDEX_PATH.write_text(html, encoding="utf-8")
    return changes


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
    bak = ROOT / "backups" / f"v700_{stamp}"
    bak.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BOT_PATH, bak / "bot.py")
    shutil.copy2(INDEX_PATH, bak / "index.html")
    try:
        ic = patch_index(INDEX_PATH.read_text(encoding="utf-8"))
        cnt = verify()
        print("index.html:", ic)
        print(f"Проверено <script>: {cnt} | Бэкап: {bak}")
    except Exception as exc:
        shutil.copy2(bak / "bot.py", BOT_PATH)
        shutil.copy2(bak / "index.html", INDEX_PATH)
        print(f"ОШИБКА, выполнен откат: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
