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

V800_CSS = r"""/* @V800:CRASH:CSS:START */
#crash-screen {
  background: radial-gradient(circle at 50% 0%, #101b3d 0%, #060a17 58%, #04060f 100%) !important;
  padding: calc(8px + env(safe-area-inset-top)) 10px calc(12px + env(safe-area-inset-bottom)) !important;
  gap: 7px !important;
  align-items: stretch !important;
  justify-content: flex-start !important;
  overflow-y: auto !important;
  z-index: 28 !important;
}
#crash-screen > .close-modal,
#crash-screen > #cr-top,
#crash-screen > #cr-cvwrap,
#crash-screen > #cr-chips,
#crash-screen > #cr-timerline,
#crash-screen > #cr-bets,
#crash-screen > #cr-action {
  display: none !important;
}
#c8-shell {
  width: 100%;
  max-width: 430px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 7px;
  font-variant-numeric: tabular-nums;
}
.c8-top {
  display: flex;
  align-items: center;
  gap: 6px;
}
.c8-bal {
  background: rgba(18, 26, 52, 0.88);
  border: 1px solid rgba(255, 212, 94, 0.35);
  color: #ffd45e;
  border-radius: 999px;
  padding: 7px 12px;
  font-size: 13px;
  font-weight: 900;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  margin-right: auto;
  font-variant-numeric: tabular-nums;
}
.c8-ico {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  border: 1px solid rgba(142, 182, 255, 0.24);
  background: rgba(18, 26, 52, 0.86);
  color: #eaf2ff;
  font-size: 14px;
  font-weight: 800;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  pointer-events: auto;
}
.c8-ico.on {
  border-color: #38e8ff;
  background: rgba(56, 232, 255, 0.16);
  color: #7ef2ff;
}
.c8-strip {
  display: flex;
  align-items: center;
  gap: 5px;
  overflow-x: auto;
  scrollbar-width: none;
  padding: 2px 1px;
}
.c8-strip::-webkit-scrollbar { display: none; }
.c8-pill {
  flex: 0 0 auto;
  border-radius: 999px;
  padding: 5px 10px;
  font-size: 11px;
  font-weight: 900;
  border: 1px solid var(--c8-bd, rgba(148, 163, 184, 0.3));
  background: var(--c8-bg, rgba(30, 41, 59, 0.72));
  color: var(--c8-fg, #94a3b8);
  box-shadow: var(--c8-sh, none);
  pointer-events: auto;
  font-variant-numeric: tabular-nums;
}
.c8-pill.pop {
  animation: c8Pop 0.36s cubic-bezier(0.22, 1.4, 0.36, 1);
}
@keyframes c8Pop {
  from { transform: translateX(-10px) scale(0.76); opacity: 0.2; }
  to { transform: translateX(0) scale(1); opacity: 1; }
}
.c8-stage {
  position: relative;
  width: 100%;
  height: 43vh;
  min-height: 248px;
  max-height: 360px;
  border-radius: 20px;
  overflow: hidden;
  border: 1px solid rgba(130, 174, 255, 0.22);
  background: #060b18;
  box-shadow: inset 0 0 36px rgba(0, 0, 0, 0.55);
}
#c8-canvas {
  width: 100%;
  height: 100%;
  display: block;
}
.c8-panel {
  background: rgba(13, 20, 40, 0.9);
  border: 1px solid rgba(130, 174, 255, 0.2);
  border-radius: 18px;
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.c8-amt-row {
  display: flex;
  align-items: center;
  gap: 5px;
}
#c8-stake {
  flex: 1;
  min-width: 72px;
  background: #070d1f;
  border: 1px solid rgba(130, 174, 255, 0.28);
  border-radius: 12px;
  color: #fff;
  font-size: 18px;
  font-weight: 900;
  text-align: center;
  padding: 8px 6px;
  outline: none;
  pointer-events: auto;
  font-variant-numeric: tabular-nums;
}
#c8-stake:focus { border-color: #38e8ff; }
.c8-mini {
  border: 1px solid rgba(130, 174, 255, 0.2);
  background: rgba(255, 255, 255, 0.06);
  color: #dbeafe;
  border-radius: 10px;
  padding: 8px 8px;
  font-size: 11px;
  font-weight: 900;
  pointer-events: auto;
}
.c8-mini:active { transform: scale(0.95); }
.c8-presets {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 5px;
}
.c8-auto-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  font-size: 12px;
  font-weight: 800;
  color: #b7c9ec;
}
.c8-auto-left {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  pointer-events: auto;
}
#c8-auto-chk {
  width: 22px;
  height: 22px;
  border-radius: 7px;
  border: 1.5px solid rgba(142, 182, 255, 0.45);
  background: rgba(255, 255, 255, 0.05);
  color: #061311;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 900;
}
#c8-auto-chk.on {
  background: linear-gradient(135deg, #2ff5b2, #38e8ff);
  border-color: transparent;
}
#c8-auto-val {
  width: 78px;
  background: #070d1f;
  border: 1px solid rgba(130, 174, 255, 0.25);
  border-radius: 10px;
  color: #8eeeff;
  font-size: 13px;
  font-weight: 900;
  text-align: center;
  padding: 5px 6px;
  pointer-events: auto;
  font-variant-numeric: tabular-nums;
}
#c8-cta {
  width: 100%;
  border: none;
  border-radius: 15px;
  padding: 14px 12px;
  font-size: 16px;
  font-weight: 900;
  letter-spacing: 0.1px;
  color: #061311;
  background: linear-gradient(135deg, #38e8ff, #2ff5b2);
  box-shadow: 0 8px 24px rgba(47, 245, 178, 0.28);
  pointer-events: auto;
  font-variant-numeric: tabular-nums;
}
#c8-cta:active { transform: scale(0.98); }
#c8-cta.cash {
  background: linear-gradient(135deg, #ffe27d, #f59e0b);
  color: #1c1102;
  box-shadow: 0 8px 26px rgba(255, 212, 94, 0.42);
}
#c8-cta.queued {
  background: linear-gradient(135deg, #fb7185, #be123c);
  color: #fff;
  box-shadow: 0 8px 22px rgba(244, 63, 94, 0.3);
}
#c8-cta.wait {
  background: rgba(34, 48, 86, 0.85);
  color: #a5b8de;
  box-shadow: none;
}
.c8-feed {
  background: rgba(11, 17, 36, 0.88);
  border: 1px solid rgba(130, 174, 255, 0.18);
  border-radius: 16px;
  padding: 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.c8-tabs {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 5px;
}
.c8-tab {
  border: 1px solid rgba(130, 174, 255, 0.16);
  background: rgba(255, 255, 255, 0.04);
  color: #93a8cf;
  border-radius: 10px;
  padding: 7px;
  font-size: 12px;
  font-weight: 800;
  pointer-events: auto;
}
.c8-tab.on {
  border-color: #38e8ff;
  background: rgba(56, 232, 255, 0.14);
  color: #fff;
}
#c8-list {
  max-height: 22vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.c8-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 6px 8px;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.03);
  font-size: 12px;
}
.c8-row.won {
  background: rgba(47, 245, 178, 0.12);
  border: 1px solid rgba(47, 245, 178, 0.28);
}
.c8-row.lost {
  background: rgba(255, 94, 126, 0.08);
}
#c8-fair-pop {
  position: fixed;
  inset: 0;
  z-index: 99990;
  background: rgba(4, 7, 16, 0.82);
  backdrop-filter: blur(12px);
  display: none;
  align-items: center;
  justify-content: center;
  padding: 16px;
}
#c8-fair-card {
  width: 100%;
  max-width: 370px;
  background: #0e162e;
  border: 1px solid rgba(130, 174, 255, 0.3);
  border-radius: 20px;
  padding: 15px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 12px;
  color: #dbeafe;
  word-break: break-all;
}
/* @V800:CRASH:CSS:END */"""

V800_JS = r"""/* @V800:CRASH:JS:START */
(() => {
  "use strict";
  if (window.__c8CrashLoaded) return;
  window.__c8CrashLoaded = 1;

  const SPEED_K = 0.085;
  const BET_WINDOW_MS = 10000;
  const CRASHED_MS = 2200;
  const RESET_MS = 400;
  const MIN_BET = 1;
  const MAX_BET = 500;
  const MY_HIST_KEY = "mishkaCrashMyBetsV8";

  let active = false;
  let rafId = 0;
  let lastFrame = 0;
  let pollBusy = false;
  let lastPollAt = 0;

  let srvOffset = 0;
  let sched = [];
  let curCommit = "";
  let lastProof = "";
  let lastIdx = -1;
  let histItems = [];
  let topHistKey = "";

  let fsm = "BETTING";
  let roundIdx = -1;
  let roundStart = 0;
  let roundFlyMs = 0;
  let roundCrashMult = 1.01;
  let liveMult = 1.0;

  let activeBet = 0;
  let isPlaced = false;
  let isCashed = false;
  let cashedMult = 0;
  let cashedWin = 0;
  let cashoutBusy = false;
  let queuedBet = null;

  let autoOn = true;
  let autoTarget = 2.0;
  let feedTab = "round";
  let liveRows = [];
  let myBets = [];
  try { myBets = JSON.parse(localStorage.getItem(MY_HIST_KEY) || "[]"); } catch (_) {}

  let soundEnabled = true;
  let hapticsEnabled = true;
  let streamerMode = false;
  try {
    const p7 = JSON.parse(localStorage.getItem("mishkaPrefsV7") || "{}");
    streamerMode = Boolean(p7.hideNick || p7.hideBal);
    soundEnabled = (p7.sfxVol == null ? 60 : Number(p7.sfxVol)) > 0;
  } catch (_) {}

  let lastMilestone = 1;
  let crashedAtLocal = 0;
  let crashDisplayMult = 1.01;
  let shakeUntil = 0;
  let camScale = 1.0;
  let shards = [];
  let bgDust = Array.from({ length: 42 }, (_, i) => ({
    x: ((i * 59 + 13) % 100) / 100,
    y: ((i * 37 + 19) % 100) / 100,
    z: 0.35 + (i % 4) * 0.28,
    r: 0.8 + (i % 3) * 0.65
  }));

  let humOsc = null;
  let humGain = null;
  let humFlt = null;

  function getInitData() {
    if (window.tg && window.tg.initData) return window.tg.initData;
    try {
      const q = new URLSearchParams((location.hash || "").replace(/^#/, ""));
      return q.get("tgWebAppData") || "";
    } catch (_) {
      return "";
    }
  }

  function srvNow() {
    return Date.now() + srvOffset;
  }

  function multFromMs(tMs) {
    const s = Math.max(0, tMs) / 1000;
    const raw = Math.exp(SPEED_K * s);
    if (raw >= 25) return 25;
    return Math.max(1.0, Math.floor(100 * raw) / 100);
  }

  function pillTheme(val) {
    const v = Number(val) || 1;
    if (v < 1.5) {
      return {
        fg: "#9aa8be",
        bg: "rgba(30, 41, 59, 0.72)",
        bd: "rgba(148, 163, 184, 0.28)",
        sh: "none"
      };
    }
    if (v < 3.0) {
      return {
        fg: "#56ecff",
        bg: "rgba(10, 52, 74, 0.84)",
        bd: "rgba(56, 232, 255, 0.42)",
        sh: "0 0 10px rgba(56, 232, 255, 0.16)"
      };
    }
    if (v < 10.0) {
      return {
        fg: "#c49bff",
        bg: "rgba(46, 24, 88, 0.86)",
        bd: "rgba(167, 125, 255, 0.46)",
        sh: "0 0 12px rgba(167, 125, 255, 0.22)"
      };
    }
    return {
      fg: "#ffe083",
      bg: "linear-gradient(135deg, rgba(112, 66, 14, 0.92), rgba(132, 28, 76, 0.88))",
      bd: "rgba(255, 212, 94, 0.65)",
      sh: "0 0 16px rgba(255, 130, 178, 0.34)"
    };
  }

  function tgHaptic(kind) {
    if (!hapticsEnabled) return;
    const hf = window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.HapticFeedback;
    if (!hf) return;
    try {
      if (kind === "light") hf.impactOccurred("light");
      else if (kind === "success") hf.notificationOccurred("success");
      else if (kind === "error") hf.notificationOccurred("error");
    } catch (_) {}
  }

  function ensureHum() {
    if (!soundEnabled) {
      stopHum();
      return;
    }
    const ac = window.__AC67 || (typeof getAudio === "function" ? getAudio() : null);
    if (!ac || ac.state !== "running") return;
    if (!humOsc) {
      try {
        humOsc = ac.createOscillator();
        humFlt = ac.createBiquadFilter();
        humGain = ac.createGain();
        humOsc.type = "sawtooth";
        humOsc.frequency.value = 68;
        humFlt.type = "lowpass";
        humFlt.frequency.value = 260;
        humGain.gain.value = 0.0001;
        humOsc.connect(humFlt);
        humFlt.connect(humGain);
        humGain.connect(ac.destination);
        humOsc.start();
      } catch (_) {
        humOsc = null;
      }
    }
    if (humOsc && humFlt && humGain) {
      const l = Math.log(Math.max(1, liveMult));
      humOsc.frequency.setTargetAtTime(68 + l * 46, ac.currentTime, 0.06);
      humFlt.frequency.setTargetAtTime(240 + l * 420, ac.currentTime, 0.06);
      humGain.gain.setTargetAtTime(0.035, ac.currentTime, 0.08);
    }
  }

  function stopHum() {
    if (!humOsc) return;
    try {
      const ac = window.__AC67 || (typeof getAudio === "function" ? getAudio() : null);
      if (ac && humGain) humGain.gain.setTargetAtTime(0.0001, ac.currentTime, 0.05);
      const o = humOsc;
      setTimeout(() => { try { o.stop(); } catch (_) {} }, 120);
    } catch (_) {}
    humOsc = null;
    humGain = null;
    humFlt = null;
  }

  function playChord(win) {
    if (!soundEnabled) return;
    const ac = window.__AC67 || (typeof getAudio === "function" ? getAudio() : null);
    if (!ac || ac.state !== "running") return;
    const notes = win ? [523.25, 659.25, 783.99, 1046.5] : [196.0, 146.83, 98.0];
    notes.forEach((f, idx) => {
      try {
        const o = ac.createOscillator();
        const g = ac.createGain();
        const t = ac.currentTime + idx * (win ? 0.045 : 0.06);
        o.type = win ? "triangle" : "sawtooth";
        o.frequency.setValueAtTime(f, t);
        g.gain.setValueAtTime(0.0001, t);
        g.gain.exponentialRampToValueAtTime(win ? 0.09 : 0.08, t + 0.015);
        g.gain.exponentialRampToValueAtTime(0.0001, t + (win ? 0.28 : 0.24));
        o.connect(g);
        g.connect(ac.destination);
        o.start(t);
        o.stop(t + 0.3);
      } catch (_) {}
    });
  }

  function saveMyBet(rec) {
    const existing = myBets.find((x) => x.idx === rec.idx);
    if (existing) Object.assign(existing, rec);
    else myBets.unshift(rec);
    myBets = myBets.slice(0, 30);
    try { localStorage.setItem(MY_HIST_KEY, JSON.stringify(myBets)); } catch (_) {}
  }

  function mountShell() {
    const scr = document.getElementById("crash-screen");
    if (!scr || document.getElementById("c8-shell")) return;
    const sh = document.createElement("div");
    sh.id = "c8-shell";
    sh.innerHTML =
      '<div class="c8-top">' +
        '<div class="c8-bal">⭐ <span id="c8-bal-val">0</span></div>' +
        '<button id="c8-btn-sfx" class="c8-ico' + (soundEnabled ? " on" : "") + '">' + (soundEnabled ? "🔊" : "🔇") + '</button>' +
        '<button id="c8-btn-str" class="c8-ico' + (streamerMode ? " on" : "") + '">🎥</button>' +
        '<button id="c8-btn-fair" class="c8-ico">🛡</button>' +
        '<button id="c8-btn-exit" class="c8-ico">✕</button>' +
      '</div>' +
      '<div id="c8-strip" class="c8-strip"></div>' +
      '<div class="c8-stage"><canvas id="c8-canvas"></canvas></div>' +
      '<div class="c8-panel">' +
        '<div class="c8-amt-row">' +
          '<button class="c8-mini" data-op="min">MIN</button>' +
          '<button class="c8-mini" data-op="half">½</button>' +
          '<input id="c8-stake" type="number" inputmode="numeric" min="1" max="500" value="10">' +
          '<button class="c8-mini" data-op="dbl">2×</button>' +
          '<button class="c8-mini" data-op="max">MAX</button>' +
        '</div>' +
        '<div class="c8-presets">' +
          '<button class="c8-mini" data-set="10">10 ⭐</button>' +
          '<button class="c8-mini" data-set="50">50 ⭐</button>' +
          '<button class="c8-mini" data-set="100">100 ⭐</button>' +
          '<button class="c8-mini" data-set="250">250 ⭐</button>' +
        '</div>' +
        '<div class="c8-auto-row">' +
          '<div id="c8-auto-toggle" class="c8-auto-left">' +
            '<span id="c8-auto-chk" class="on">✓</span>' +
            '<span>Авто-вывод</span>' +
          '</div>' +
          '<input id="c8-auto-val" type="number" step="0.1" min="1.10" max="24.99" value="2.00">' +
        '</div>' +
        '<button id="c8-cta">Поставить 10 ⭐</button>' +
      '</div>' +
      '<div class="c8-feed">' +
        '<div class="c8-tabs">' +
          '<button id="c8-tab-round" class="c8-tab on">Текущий раунд</button>' +
          '<button id="c8-tab-mine" class="c8-tab">Мои ставки</button>' +
        '</div>' +
        '<div id="c8-list"></div>' +
      '</div>';
    scr.appendChild(sh);

    if (!document.getElementById("c8-fair-pop")) {
      const pop = document.createElement("div");
      pop.id = "c8-fair-pop";
      pop.innerHTML =
        '<div id="c8-fair-card">' +
          '<div style="display:flex;align-items:center;justify-content:space-between">' +
            '<b>🛡 Проверка честности</b>' +
            '<button id="c8-fair-x" class="c8-ico">✕</button>' +
          '</div>' +
          '<div id="c8-fair-body"></div>' +
        '</div>';
      document.body.appendChild(pop);
      pop.addEventListener("click", (e) => {
        if (e.target === pop || e.target.id === "c8-fair-x") pop.style.display = "none";
      });
    }

    const stakeEl = document.getElementById("c8-stake");
    const clampBet = (v) => Math.max(MIN_BET, Math.min(MAX_BET, parseInt(v, 10) || MIN_BET));
    stakeEl.addEventListener("input", () => {
      const c = clampBet(stakeEl.value);
      if (String(stakeEl.value).length > 3) stakeEl.value = String(c);
      updateCta();
    });

    sh.querySelectorAll("[data-op]").forEach((b) => {
      b.addEventListener("click", () => {
        const cur = clampBet(stakeEl.value);
        const bal = Math.max(MIN_BET, Math.min(MAX_BET, Number(state.stars || 0) || MAX_BET));
        if (b.dataset.op === "min") stakeEl.value = String(MIN_BET);
        else if (b.dataset.op === "max") stakeEl.value = String(bal);
        else if (b.dataset.op === "half") stakeEl.value = String(clampBet(Math.floor(cur / 2)));
        else if (b.dataset.op === "dbl") stakeEl.value = String(clampBet(cur * 2));
        tgHaptic("light");
        updateCta();
      });
    });

    sh.querySelectorAll("[data-set]").forEach((b) => {
      b.addEventListener("click", () => {
        stakeEl.value = String(clampBet(b.dataset.set));
        tgHaptic("light");
        updateCta();
      });
    });

    document.getElementById("c8-auto-toggle").addEventListener("click", () => {
      autoOn = !autoOn;
      const chk = document.getElementById("c8-auto-chk");
      chk.classList.toggle("on", autoOn);
      chk.textContent = autoOn ? "✓" : "";
      tgHaptic("light");
    });

    document.getElementById("c8-auto-val").addEventListener("change", (e) => {
      const n = Math.max(1.1, Math.min(24.99, Number(e.target.value) || 2.0));
      autoTarget = Math.round(n * 100) / 100;
      e.target.value = autoTarget.toFixed(2);
    });

    document.getElementById("c8-btn-sfx").addEventListener("click", (e) => {
      soundEnabled = !soundEnabled;
      hapticsEnabled = soundEnabled;
      e.currentTarget.classList.toggle("on", soundEnabled);
      e.currentTarget.textContent = soundEnabled ? "🔊" : "🔇";
      if (!soundEnabled) stopHum();
    });

    document.getElementById("c8-btn-str").addEventListener("click", (e) => {
      streamerMode = !streamerMode;
      e.currentTarget.classList.toggle("on", streamerMode);
      try {
        const p7 = JSON.parse(localStorage.getItem("mishkaPrefsV7") || "{}");
        p7.hideNick = streamerMode;
        p7.hideBal = streamerMode;
        localStorage.setItem("mishkaPrefsV7", JSON.stringify(p7));
        localStorage.setItem("m260HideBal", streamerMode ? "1" : "0");
      } catch (_) {}
      apiPost("/api/sync", {
        initData: getInitData(),
        best: (state && state.best) || 0,
        avatar: (state && state.avatar) || "snow",
        hideNick: streamerMode,
        hideBal: streamerMode
      });
      paintTopBalance();
      updateHUD();
    });

    document.getElementById("c8-btn-fair").addEventListener("click", () => {
      openFairModal({
        idx: roundIdx,
        mult: fsm === "CRASHED" ? crashDisplayMult : null,
        commit: curCommit,
        proof: lastProof
      });
    });

    document.getElementById("c8-btn-exit").addEventListener("click", () => {
      window.exitCrash();
    });

    document.getElementById("c8-cta").addEventListener("click", onCtaClick);

    document.getElementById("c8-tab-round").addEventListener("click", () => {
      feedTab = "round";
      document.getElementById("c8-tab-round").classList.add("on");
      document.getElementById("c8-tab-mine").classList.remove("on");
      renderFeed();
    });
    document.getElementById("c8-tab-mine").addEventListener("click", () => {
      feedTab = "mine";
      document.getElementById("c8-tab-mine").classList.add("on");
      document.getElementById("c8-tab-round").classList.remove("on");
      renderFeed();
    });
  }

  function openFairModal(item) {
    const pop = document.getElementById("c8-fair-pop");
    const body = document.getElementById("c8-fair-body");
    if (!pop || !body) return;
    body.innerHTML =
      '<div>Раунд: <b>#' + (item.idx != null ? item.idx : "—") + '</b></div>' +
      (item.mult != null
        ? '<div>Точка обвала: <b>' + Number(item.mult).toFixed(2) + '×</b></div>'
        : '<div>Статус: <b>Идёт раунд (сид раскроется после финала)</b></div>') +
      '<div>SHA-256 commit:<br><span style="color:#8eeeff">' + escH(item.commit || "ожидание синхронизации") + '</span></div>' +
      (item.proof
        ? '<div>Раскрытый server_seed (HMAC proof):<br><span style="color:#2ff5b2">' + escH(item.proof) + '</span></div>'
        : "");
    pop.style.display = "flex";
  }

  function paintTopBalance() {
    const el = document.getElementById("c8-bal-val");
    if (!el) return;
    el.textContent = streamerMode ? "•••" : String(Math.floor(Number((state && state.stars) || 0)));
    const strBtn = document.getElementById("c8-btn-str");
    if (strBtn) strBtn.classList.toggle("on", streamerMode);
  }

  function renderStrip() {
    const strip = document.getElementById("c8-strip");
    if (!strip) return;
    const key = histItems.map((x) => String(x.idx) + ":" + Number(x.mult).toFixed(2)).join("|");
    if (key === topHistKey) return;
    const isNew = Boolean(topHistKey);
    topHistKey = key;
    strip.innerHTML = histItems.slice(0, 20).map((it, i) => {
      const th = pillTheme(it.mult);
      return (
        '<button class="c8-pill' + (isNew && i === 0 ? " pop" : "") + '" data-hidx="' + i + '" ' +
        'style="--c8-fg:' + th.fg + ';--c8-bg:' + th.bg + ';--c8-bd:' + th.bd + ';--c8-sh:' + th.sh + '">' +
        Number(it.mult).toFixed(2) + '×</button>'
      );
    }).join("");
    strip.querySelectorAll("[data-hidx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const it = histItems[Number(btn.dataset.hidx)];
        if (it) openFairModal(it);
      });
    });
  }

  function renderFeed() {
    const box = document.getElementById("c8-list");
    if (!box) return;
    if (feedTab === "mine") {
      if (!myBets.length) {
        box.innerHTML = '<div style="text-align:center;color:#93a8cf;font-size:12px;padding:8px">Ставок пока нет</div>';
        return;
      }
      box.innerHTML = myBets.map((b) => {
        const cls = b.status === "win" ? " won" : (b.status === "loss" ? " lost" : "");
        const right = b.status === "win"
          ? '<span style="color:#2ff5b2;font-weight:900">' + Number(b.mult).toFixed(2) + '× · +' + b.win + ' ⭐</span>'
          : (b.status === "loss"
            ? '<span style="color:#ff6b7a;font-weight:800">−' + b.amt + ' ⭐</span>'
            : '<span style="color:#ffd45e;font-weight:800">В игре</span>');
        return (
          '<div class="c8-row' + cls + '">' +
            '<span>#' + b.idx + ' · ' + b.time + ' · <b>' + b.amt + ' ⭐</b></span>' +
            right +
          '</div>'
        );
      }).join("");
      return;
    }

    if (!liveRows.length) {
      box.innerHTML = '<div style="text-align:center;color:#93a8cf;font-size:12px;padding:8px">Ожидание ставок текущего раунда</div>';
      return;
    }
    box.innerHTML = liveRows.map((x) => {
      const won = Boolean(x.cash);
      const val = won
        ? Number(x.mult).toFixed(2) + '× · +' + Math.floor(x.amt * x.mult) + ' ⭐'
        : (fsm === "FLYING" ? liveMult.toFixed(2) + '×' : "—");
      return (
        '<div class="c8-row' + (won ? " won" : "") + '">' +
          '<span>' + escH(x.name) + ' · <b>' + x.amt + ' ⭐</b></span>' +
          '<span style="font-weight:900;color:' + (won ? "#2ff5b2" : "#93a8cf") + '">' + val + '</span>' +
        '</div>'
      );
    }).join("");
  }

  function updateCta() {
    const btn = document.getElementById("c8-cta");
    const stakeEl = document.getElementById("c8-stake");
    if (!btn || !stakeEl) return;
    const stake = Math.max(MIN_BET, Math.min(MAX_BET, parseInt(stakeEl.value, 10) || MIN_BET));
    if (fsm === "BETTING") {
      if (isPlaced) {
        btn.className = "wait";
        btn.textContent = "Ставка " + activeBet + " ⭐ принята";
      } else {
        btn.className = "";
        btn.textContent = "Поставить " + stake + " ⭐";
      }
    } else if (fsm === "FLYING") {
      if (isPlaced && !isCashed) {
        btn.className = "cash";
        btn.textContent = "Забрать " + (activeBet * liveMult).toFixed(2) + " ⭐";
      } else if (queuedBet) {
        btn.className = "queued";
        btn.textContent = "Отменить очередь (" + queuedBet.amt + " ⭐)";
      } else {
        btn.className = "";
        btn.textContent = "В очередь на след. раунд (" + stake + " ⭐)";
      }
    } else {
      if (queuedBet) {
        btn.className = "queued";
        btn.textContent = "Отменить очередь (" + queuedBet.amt + " ⭐)";
      } else {
        btn.className = "wait";
        btn.textContent = "Новый раунд…";
      }
    }
  }

  async function placeBetNow(amt, autoVal) {
    if (isPlaced) return;
    const r = await apiPost("/api/crash/bet", {
      initData: getInitData(),
      amount: amt,
      auto: autoVal
    });
    if (r && r.ok) {
      if (r.stars != null) {
        state.stars = Number(r.stars);
        saveState();
      }
      isPlaced = true;
      isCashed = false;
      activeBet = amt;
      saveMyBet({
        idx: roundIdx,
        time: new Date().toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" }),
        amt,
        status: "open",
        mult: 0,
        win: 0
      });
      tgHaptic("light");
      paintTopBalance();
      updateCta();
      renderFeed();
    } else if (r && r.error === "stars") {
      toast("Не хватает звёзд", true);
    }
  }

  async function doCashoutNow() {
    if (!isPlaced || isCashed || cashoutBusy || fsm !== "FLYING") return;
    cashoutBusy = true;
    const r = await apiPost("/api/crash/cashout", {
      initData: getInitData(),
      idx: roundIdx
    });
    cashoutBusy = false;
    if (r && r.ok) {
      isCashed = true;
      cashedMult = Number(r.mult);
      cashedWin = Number(r.win);
      if (r.stars != null) {
        state.stars = Number(r.stars);
        saveState();
      }
      saveMyBet({ idx: roundIdx, status: "win", mult: cashedMult, win: cashedWin });
      playChord(true);
      tgHaptic("success");
      paintTopBalance();
      updateCta();
      renderFeed();
    }
  }

  function onCtaClick() {
    const stakeEl = document.getElementById("c8-stake");
    const stake = Math.max(MIN_BET, Math.min(MAX_BET, parseInt(stakeEl.value, 10) || MIN_BET));
    const autoVal = autoOn ? autoTarget : null;
    if (fsm === "BETTING") {
      if (!isPlaced) placeBetNow(stake, autoVal);
    } else if (fsm === "FLYING") {
      if (isPlaced && !isCashed) doCashoutNow();
      else if (queuedBet) {
        queuedBet = null;
        tgHaptic("light");
        updateCta();
      } else {
        queuedBet = { amt: stake, auto: autoVal };
        tgHaptic("light");
        updateCta();
      }
    } else if (queuedBet) {
      queuedBet = null;
      updateCta();
    }
  }

  function spawnCrashShards(px, py) {
    shards = Array.from({ length: 28 }, (_, i) => {
      const a = (Math.PI * 2 * i) / 28 + (Math.random() - 0.5) * 0.25;
      const sp = 90 + Math.random() * 190;
      return {
        x: px,
        y: py,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp - 70,
        sz: 3 + Math.random() * 4.5,
        life: 0.75 + Math.random() * 0.55,
        maxLife: 1.3,
        col: i % 3 === 0 ? "#ffe083" : (i % 3 === 1 ? "#ff6b7a" : "#7ef2ff")
      };
    });
  }

  async function pollServer() {
    if (!active || pollBusy) return;
    pollBusy = true;
    lastPollAt = Date.now();
    try {
      const r = await apiPost("/api/crash/state", { initData: getInitData() });
      if (r && r.ok) {
        srvOffset = Number(r.now) - Date.now();
        sched = Array.isArray(r.schedule) ? r.schedule : [];
        curCommit = r.commit || curCommit;
        lastProof = r.lastProof || lastProof;
        lastIdx = r.lastIdx != null ? Number(r.lastIdx) : lastIdx;
        if (Array.isArray(r.historyItems)) histItems = r.historyItems;
        else if (Array.isArray(r.hist)) {
          histItems = r.hist.map((m, k) => ({
            idx: Math.max(0, (r.idx || 0) - 1 - k),
            mult: Number(m),
            commit: k === 0 ? curCommit : "",
            proof: k === 0 ? lastProof : ""
          }));
        }
        liveRows = Array.isArray(r.bets) ? r.bets : [];
        if (r.wallet != null) {
          state.stars = Number(r.wallet);
          saveState();
        }
        if (r.me) {
          isPlaced = true;
          activeBet = Number(r.me.amt || activeBet);
          if (r.me.cash && !isCashed) {
            isCashed = true;
            cashedMult = Number(r.me.mult);
            cashedWin = Math.floor(activeBet * cashedMult);
            saveMyBet({ idx: roundIdx, status: "win", mult: cashedMult, win: cashedWin });
            playChord(true);
            tgHaptic("success");
          }
        }
        if (fsm === "CRASHED" && r.lastMult != null && Number(r.lastIdx) === roundIdx) {
          crashDisplayMult = Number(r.lastMult);
        }
        paintTopBalance();
        renderStrip();
        renderFeed();
      }
    } catch (_) {}
    pollBusy = false;
  }

  function stepFsm(dt) {
    const ms = srvNow();
    if (!sched.length) return;
    let cur = null;
    for (let i = 0; i < sched.length; i++) {
      const s = sched[i];
      if (ms >= s.start && ms < s.start + BET_WINDOW_MS + s.fly) {
        cur = s;
        break;
      }
    }
    if (!cur) return;

    if (cur.idx !== roundIdx) {
      if (roundIdx >= 0 && fsm === "FLYING") {
        fsm = "CRASHED";
        crashedAtLocal = performance.now();
        const found = histItems.find((x) => Number(x.idx) === roundIdx);
        crashDisplayMult = found ? Number(found.mult) : liveMult;
        if (isPlaced && !isCashed) {
          saveMyBet({ idx: roundIdx, status: "loss", mult: crashDisplayMult, win: 0 });
        }
        stopHum();
        playChord(false);
        tgHaptic("error");
        shakeUntil = performance.now() + 140;
        spawnCrashShards(window.__c8Rx || 180, window.__c8Ry || 120);
        pollServer();
      }
      roundIdx = cur.idx;
      roundStart = cur.start;
      roundFlyMs = cur.fly;
      roundCrashMult = Number(cur.mult || 25);
      isPlaced = false;
      isCashed = false;
      cashedMult = 0;
      cashedWin = 0;
      lastMilestone = 1;
      if (queuedBet) {
        const qb = queuedBet;
        queuedBet = null;
        placeBetNow(qb.amt, qb.auto);
      }
    }

    const sinceCrash = performance.now() - crashedAtLocal;
    if (fsm === "CRASHED" && sinceCrash < CRASHED_MS) {
      updateCta();
      return;
    }
    if (fsm === "CRASHED" && sinceCrash < CRASHED_MS + RESET_MS) {
      fsm = "RESETTING";
      camScale += (1.0 - camScale) * Math.min(1, dt * 10);
      updateCta();
      return;
    }

    const off = ms - roundStart;
    if (off < BET_WINDOW_MS) {
      fsm = "BETTING";
      liveMult = 1.0;
      camScale += (1.0 - camScale) * Math.min(1, dt * 8);
      stopHum();
    } else {
      const flyElapsed = Math.min(roundFlyMs, off - BET_WINDOW_MS);
      fsm = "FLYING";
      liveMult = Math.min(roundCrashMult, multFromMs(flyElapsed));
      camScale += (Math.min(2.6, 1 + (liveMult - 1) * 0.14) - camScale) * Math.min(1, dt * 4);
      ensureHum();
      [2, 5, 10].forEach((mMark) => {
        if (liveMult >= mMark && lastMilestone < mMark) {
          lastMilestone = mMark;
          tgHaptic("light");
        }
      });
    }
    updateCta();
  }

  function drawScene(dt) {
    const cv = document.getElementById("c8-canvas");
    if (!cv) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const w = Math.max(100, cv.clientWidth || 340);
    const h = Math.max(100, cv.clientHeight || 260);
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {
      cv.width = Math.round(w * dpr);
      cv.height = Math.round(h * dpr);
    }
    const c = cv.getContext("2d");
    c.setTransform(dpr, 0, 0, dpr, 0, 0);

    const nowP = performance.now();
    const isCrashPhase = fsm === "CRASHED";
    const glowHue = isCrashPhase ? 350 : Math.min(315, 192 + Math.log(Math.max(1, liveMult)) * 38);

    c.save();
    if (nowP < shakeUntil) {
      c.translate((Math.random() - 0.5) * 8, (Math.random() - 0.5) * 6);
    }

    c.fillStyle = "#060b18";
    c.fillRect(0, 0, w, h);

    const g1 = c.createRadialGradient(w * 0.28, h * 0.25, 10, w * 0.28, h * 0.25, w * 0.75);
    g1.addColorStop(0, "hsla(" + glowHue.toFixed(0) + ", 88%, 54%, " + (liveMult >= 5 ? "0.24" : "0.14") + ")");
    g1.addColorStop(1, "rgba(6, 11, 24, 0)");
    c.fillStyle = g1;
    c.fillRect(0, 0, w, h);

    const speedFactor = fsm === "FLYING" ? (1 + Math.log(Math.max(1, liveMult)) * 2.1) : 0.25;
    c.strokeStyle = "rgba(130, 174, 255, 0.08)";
    c.lineWidth = 1;
    const gridStep = Math.max(28, 52 / Math.sqrt(camScale));
    const gxOff = (nowP * 0.03 * speedFactor) % gridStep;
    const gyOff = (nowP * 0.018 * speedFactor) % gridStep;
    for (let x = -gxOff; x < w; x += gridStep) {
      c.beginPath();
      c.moveTo(x, 0);
      c.lineTo(x, h);
      c.stroke();
    }
    for (let y = gyOff; y < h; y += gridStep) {
      c.beginPath();
      c.moveTo(0, y);
      c.lineTo(w, y);
      c.stroke();
    }

    bgDust.forEach((p) => {
      p.x -= dt * 0.04 * p.z * speedFactor;
      p.y += dt * 0.018 * p.z * speedFactor;
      if (p.x < 0) p.x += 1;
      if (p.y > 1) p.y -= 1;
      c.fillStyle = "rgba(210, 232, 255, 0.42)";
      c.beginPath();
      c.arc(p.x * w, p.y * h, p.r, 0, Math.PI * 2);
      c.fill();
    });

    const padL = 22;
    const padB = 26;
    const spanX = w - 76;
    const spanY = h - 78;
    const prog = fsm === "FLYING" || isCrashPhase
      ? Math.min(1, Math.log(Math.max(1, isCrashPhase ? crashDisplayMult : liveMult)) / Math.log(25))
      : 0;
    const ex = padL + spanX * Math.min(0.84, 0.14 + 0.72 * Math.pow(prog, 0.68));
    const ey = (h - padB) - spanY * Math.min(0.82, 0.1 + 0.76 * Math.pow(prog, 0.78));
    const cx = padL + (ex - padL) * 0.62;
    const cy = (h - padB) - ((h - padB) - ey) * 0.14;
    window.__c8Rx = ex;
    window.__c8Ry = ey;

    if (fsm === "FLYING" || isCrashPhase) {
      const strokeCol = isCrashPhase ? "#ff5d7a" : "hsl(" + glowHue.toFixed(0) + ", 96%, 64%)";
      const area = c.createLinearGradient(0, ey, 0, h - padB);
      area.addColorStop(0, isCrashPhase ? "rgba(255, 93, 122, 0.24)" : "hsla(" + glowHue.toFixed(0) + ", 92%, 58%, 0.26)");
      area.addColorStop(1, "rgba(6, 11, 24, 0)");
      c.fillStyle = area;
      c.beginPath();
      c.moveTo(padL, h - padB);
      c.quadraticCurveTo(cx, cy, ex, ey);
      c.lineTo(ex, h - padB);
      c.closePath();
      c.fill();

      c.strokeStyle = strokeCol;
      c.lineWidth = 3.4;
      c.lineCap = "round";
      c.beginPath();
      c.moveTo(padL, h - padB);
      c.quadraticCurveTo(cx, cy, ex, ey);
      c.stroke();

      if (fsm === "FLYING") {
        const ang = Math.atan2(ey - cy, ex - cx);
        const vib = liveMult >= 4 ? (Math.random() - 0.5) * 1.8 : 0;
        c.save();
        c.translate(ex + vib, ey + vib);
        c.rotate(ang);
        const fl = 14 + Math.random() * 11;
        c.fillStyle = "#38e8ff";
        c.beginPath();
        c.moveTo(-14, -5);
        c.lineTo(-14 - fl, 0);
        c.lineTo(-14, 5);
        c.closePath();
        c.fill();
        c.fillStyle = "#f8fbff";
        c.beginPath();
        c.ellipse(0, 0, 17, 9, 0, 0, Math.PI * 2);
        c.fill();
        c.fillStyle = "#ff5d7a";
        c.beginPath();
        c.moveTo(11, -5);
        c.lineTo(23, 0);
        c.lineTo(11, 5);
        c.closePath();
        c.fill();
        c.font = "12px sans-serif";
        c.textAlign = "center";
        c.textBaseline = "middle";
        c.fillText("🐻", 1, 0.5);
        c.restore();
      }
    }

    shards.forEach((s) => {
      s.x += s.vx * dt;
      s.y += s.vy * dt;
      s.vy += 320 * dt;
      s.life -= dt;
      if (s.life > 0) {
        c.globalAlpha = Math.max(0, s.life / s.maxLife);
        c.fillStyle = s.col;
        c.fillRect(s.x - s.sz / 2, s.y - s.sz / 2, s.sz, s.sz);
      }
    });
    shards = shards.filter((s) => s.life > 0);
    c.globalAlpha = 1;

    c.textAlign = "center";
    c.textBaseline = "middle";
    if (fsm === "BETTING") {
      const leftMs = Math.max(0, BET_WINDOW_MS - (srvNow() - roundStart));
      const sec = Math.ceil(leftMs / 1000);
      c.fillStyle = "#93a8cf";
      c.font = "800 13px system-ui, sans-serif";
      c.fillText("ПРИЁМ СТАВОК", w * 0.5, h * 0.34);
      c.fillStyle = "#ffffff";
      c.font = "900 44px system-ui, sans-serif";
      c.fillText(sec + " с", w * 0.5, h * 0.5);
      const barW = w * 0.62;
      const bx = (w - barW) * 0.5;
      const by = h * 0.67;
      c.fillStyle = "rgba(255, 255, 255, 0.12)";
      c.fillRect(bx, by, barW, 6);
      c.fillStyle = "#38e8ff";
      c.fillRect(bx, by, barW * (leftMs / BET_WINDOW_MS), 6);
    } else if (isCrashPhase) {
      c.fillStyle = "#ff5d7a";
      c.font = "900 14px system-ui, sans-serif";
      c.fillText("CRASHED @", w * 0.5, h * 0.35);
      c.font = "900 44px system-ui, sans-serif";
      c.fillText(crashDisplayMult.toFixed(2) + "×", w * 0.5, h * 0.5);
    } else {
      c.fillStyle = "#ffffff";
      c.shadowColor = "rgba(56, 232, 255, 0.45)";
      c.shadowBlur = 18;
      c.font = "900 48px system-ui, sans-serif";
      c.fillText(liveMult.toFixed(2) + "×", w * 0.5, h * 0.45);
      c.shadowBlur = 0;
      if (isCashed) {
        c.fillStyle = "#2ff5b2";
        c.font = "900 14px system-ui, sans-serif";
        c.fillText("Забрано " + cashedMult.toFixed(2) + "× · +" + cashedWin + " ⭐", w * 0.5, h * 0.6);
      }
    }

    c.restore();
  }

  function frame(now) {
    if (!active) {
      rafId = 0;
      return;
    }
    const dt = Math.min(0.05, Math.max(0.001, (now - (lastFrame || now)) / 1000));
    lastFrame = now;
    if (Date.now() - lastPollAt > 450) pollServer();
    stepFsm(dt);
    drawScene(dt);
    rafId = requestAnimationFrame(frame);
  }

  window.openCrash = function () {
    mountShell();
    document.getElementById("menu").style.display = "none";
    document.getElementById("crash-screen").style.display = "flex";
    active = true;
    isCrash = false;
    lastFrame = performance.now();
    paintTopBalance();
    updateCta();
    renderFeed();
    pollServer();
    if (!rafId) rafId = requestAnimationFrame(frame);
  };

  window.exitCrash = function () {
    active = false;
    stopHum();
    if (rafId) {
      cancelAnimationFrame(rafId);
      rafId = 0;
    }
    document.getElementById("crash-screen").style.display = "none";
    document.getElementById("menu").style.display = "flex";
    updateHUD();
  };

  document.addEventListener("visibilitychange", () => {
    if (!active) return;
    if (document.hidden) {
      stopHum();
    } else {
      lastFrame = performance.now();
      pollServer();
      if (!rafId) rafId = requestAnimationFrame(frame);
    }
  });
})();
/* @V800:CRASH:JS:END */"""

def patch_index(html: str) -> list[str]:
    changes: list[str] = []
    html = re.sub(
        r"\n*/\* @V800:CRASH:CSS:START \*/.*?/\* @V800:CRASH:CSS:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )
    html = re.sub(
        r"\n*/\* @V800:CRASH:JS:START \*/.*?/\* @V800:CRASH:JS:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )
    if "/* @V700:CSS:END */" in html:
        html = html.replace(
            "/* @V700:CSS:END */",
            f"/* @V700:CSS:END */\n{V800_CSS}",
            1,
        )
        changes.append("добавлены стили нового экрана Краша v800")
    if "/* @V700:JS:END */" in html:
        html = html.replace(
            "/* @V700:JS:END */",
            f"/* @V700:JS:END */\n{V800_JS}",
            1,
        )
        changes.append("подключён движок Краша v800")
    INDEX_PATH.write_text(html, encoding="utf-8")
    return changes


def patch_bot(text: str) -> list[str]:
    changes: list[str] = []
    old_ret = "    hist = [cr_mult_of(idx - 1 - k) for k in range(20) if idx - 1 - k >= 0]"
    new_ret = (
        "    hist = [cr_mult_of(idx - 1 - k) for k in range(20) if idx - 1 - k >= 0]\n"
        "    history_items = [\n"
        "        {\n"
        '            "idx": idx - 1 - k,\n'
        '            "mult": cr_mult_of(idx - 1 - k),\n'
        '            "commit": cr_proof_of(idx - 1 - k)["commit"],\n'
        '            "proof": cr_proof_of(idx - 1 - k)["proof"],\n'
        "        }\n"
        "        for k in range(20)\n"
        "        if idx - 1 - k >= 0\n"
        "    ]"
    )
    if old_ret in text and "history_items =" not in text:
        text = text.replace(old_ret, new_ret, 1)
        text = text.replace(
            '"hist": hist, "online": online,',
            '"hist": hist, "historyItems": history_items, "online": online,',
            1,
        )
        BOT_PATH.write_text(text, encoding="utf-8")
        changes.append("в /api/crash/state добавлен массив historyItems с commit и proof")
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
    bak = ROOT / "backups" / f"v800_{stamp}"
    bak.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BOT_PATH, bak / "bot.py")
    shutil.copy2(INDEX_PATH, bak / "index.html")
    try:
        ic = patch_index(INDEX_PATH.read_text(encoding="utf-8"))
        bc = patch_bot(BOT_PATH.read_text(encoding="utf-8"))
        cnt = verify()
        print("index.html:", ic or ["уже актуально"])
        print("bot.py:", bc or ["уже актуально"])
        print(f"Проверено <script>: {cnt} | Бэкап: {bak}")
    except Exception as exc:
        shutil.copy2(bak / "bot.py", BOT_PATH)
        shutil.copy2(bak / "index.html", INDEX_PATH)
        print(f"ОШИБКА, выполнен откат: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
