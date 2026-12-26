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

PACK_325 = r"""<!-- ===== ПАКЕТ 325 · ПОЛНОЕ ВИЗУАЛЬНОЕ ОБНОВЛЕНИЕ, ЖИВЫЕ АНИМАЦИИ ВО ВСЕХ ВКЛАДКАХ И WEB AUDIO ===== -->
<style id="m325-live-style">
:root {
  --m325-ease: cubic-bezier(0.22, 1.32, 0.36, 1);
  --m325-soft: cubic-bezier(0.16, 1, 0.3, 1);
  --m325-mint: #6ee7b7;
  --m325-sky: #7dd3fc;
  --m325-lav: #c4b5fd;
  --m325-gold: #fef08a;
  --m325-glass: rgba(16, 26, 48, 0.72);
  --m325-stroke: rgba(148, 197, 255, 0.22);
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

#m260-shell {
  opacity: 1 !important;
  visibility: visible !important;
}

/* Живой полярный фон на меню и всех игровых экранах */
body.m260-on #menu,
#crash-screen,
#tower-screen,
#arena-screen,
#upg2-screen {
  background-color: #060b16 !important;
  background-image:
    radial-gradient(ellipse 75% 44% at 18% 0%, rgba(52, 211, 153, 0.2), transparent 62%),
    radial-gradient(ellipse 72% 46% at 86% 6%, rgba(56, 189, 248, 0.22), transparent 64%),
    radial-gradient(ellipse 68% 42% at 50% 96%, rgba(167, 139, 250, 0.16), transparent 66%) !important;
}

#m325-aurora-layer {
  position: fixed;
  inset: -18%;
  pointer-events: none;
  z-index: 0;
  opacity: 0.55;
  background:
    radial-gradient(circle at 24% 22%, rgba(110, 231, 183, 0.18), transparent 36%),
    radial-gradient(circle at 76% 28%, rgba(125, 211, 252, 0.18), transparent 38%),
    radial-gradient(circle at 52% 72%, rgba(196, 181, 253, 0.14), transparent 40%);
  animation: m325AuroraDrift 16s ease-in-out infinite alternate;
  will-change: transform, opacity;
}

@keyframes m325AuroraDrift {
  0% {
    transform: translate3d(-2.5%, -1.5%, 0) scale(1);
    opacity: 0.44;
  }
  50% {
    transform: translate3d(2%, 1.8%, 0) scale(1.05);
    opacity: 0.64;
  }
  100% {
    transform: translate3d(-1%, 2.6%, 0) scale(1.02);
    opacity: 0.5;
  }
}

/* Обновлённое стекло для шапки, нижней панели и карточек всех вкладок */
#m260-topbar {
  background: rgba(8, 14, 28, 0.78) !important;
  backdrop-filter: blur(16px) saturate(140%) !important;
  -webkit-backdrop-filter: blur(16px) saturate(140%) !important;
  border-bottom: 1px solid rgba(125, 211, 252, 0.2) !important;
  box-shadow: 0 8px 28px rgba(2, 6, 18, 0.42) !important;
}

#m260-tabbar {
  background: rgba(10, 18, 34, 0.84) !important;
  backdrop-filter: blur(18px) saturate(150%) !important;
  -webkit-backdrop-filter: blur(18px) saturate(150%) !important;
  border: 1px solid rgba(148, 197, 255, 0.24) !important;
  box-shadow:
    0 12px 32px rgba(2, 6, 18, 0.56),
    inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
}

.m260-tab {
  position: relative;
  overflow: hidden;
  border-radius: 14px !important;
}

.m260-tab.act {
  background: linear-gradient(135deg, rgba(110, 231, 183, 0.2), rgba(125, 211, 252, 0.18)) !important;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.16),
    0 4px 14px rgba(56, 189, 248, 0.18) !important;
}

#m260-top-ava,
#m260-prof-ava {
  animation: m325AvaGlow 4.4s ease-in-out infinite;
}

@keyframes m325AvaGlow {
  0%, 100% {
    box-shadow: 0 0 0 2px rgba(110, 231, 183, 0.45), 0 0 12px rgba(56, 189, 248, 0.22);
  }
  50% {
    box-shadow: 0 0 0 2.5px rgba(125, 211, 252, 0.72), 0 0 20px rgba(196, 181, 253, 0.36);
  }
}

.m260-game-card,
.m260-link-row,
.m-qwrap,
.m-ach,
.inv-card,
.ps-card,
.m-hitem {
  position: relative;
  overflow: hidden;
  background: var(--m325-glass) !important;
  backdrop-filter: blur(12px) saturate(130%) !important;
  -webkit-backdrop-filter: blur(12px) saturate(130%) !important;
  border: 1px solid var(--m325-stroke) !important;
  box-shadow:
    0 10px 26px rgba(3, 8, 20, 0.36),
    inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
}

.m260-game-card::after,
#cr-action:not(.cool)::after,
#tw-start:not(:disabled)::after,
#ar-action:not(.cool):not(.cancel)::after,
#u2-go:not(:disabled)::after,
#m-wspin:not(:disabled)::after {
  content: "";
  position: absolute;
  top: 0;
  bottom: 0;
  left: -65%;
  width: 44%;
  pointer-events: none;
  background: linear-gradient(
    105deg,
    transparent 0%,
    rgba(255, 255, 255, 0.14) 50%,
    transparent 100%
  );
  transform: skewX(-18deg);
  animation: m325Sheen 6.5s ease-in-out infinite;
}

@keyframes m325Sheen {
  0%, 72% {
    left: -65%;
    opacity: 0;
  }
  80% {
    opacity: 1;
  }
  100% {
    left: 135%;
    opacity: 0;
  }
}

#cr-action:not(.cool),
#tw-start:not(:disabled),
#ar-action:not(.cool):not(.cancel),
#u2-go:not(:disabled),
#m-wspin:not(:disabled),
#m260-top-plus {
  position: relative;
  overflow: hidden;
  background: linear-gradient(125deg, #34d399, #38bdf8 54%, #a78bfa) !important;
  background-size: 190% 190% !important;
  color: #051320 !important;
  border-color: transparent !important;
  animation: m325BtnFlow 5.5s ease-in-out infinite;
}

@keyframes m325BtnFlow {
  0%, 100% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
}

/* Каскадное всплытие карточек при переключении любой вкладки */
.m325-enter {
  animation: m325PaneIn 360ms var(--m325-ease) both;
  animation-delay: var(--m325-delay, 0ms);
}

@keyframes m325PaneIn {
  0% {
    opacity: 0;
    transform: translate3d(0, 12px, 0) scale(0.982);
  }
  100% {
    opacity: 1;
    transform: translate3d(0, 0, 0) scale(1);
  }
}

/* Мягкое открытие нижних шторок */
[id$="-sheet"] {
  border-top: 1px solid rgba(125, 211, 252, 0.34) !important;
  box-shadow: 0 -16px 44px rgba(2, 6, 18, 0.62) !important;
  animation: m325SheetRise 290ms var(--m325-soft);
}

@keyframes m325SheetRise {
  0% {
    opacity: 0.72;
    transform: translate3d(0, 18px, 0);
  }
  100% {
    opacity: 1;
    transform: translate3d(0, 0, 0);
  }
}

/* Воздушные нажатия */
button,
.btn,
.card-btn,
.m260-tab,
.m260-game-card,
.m260-link-row,
.m260-gold-btn,
.m260-slide-cta,
.m288-today-btn,
.m288-gf-btn,
.m289-qbtn,
.m289-sort-btn,
.m289-htab,
.u2-g,
.u2-chip,
.u2-pf-btn,
.tw-door,
.tw-chip,
.ar-chip,
.bet-chip,
.cr-chip,
.m-chip,
.m-rep,
.ps-card,
.ps-tab,
.ps-btn,
.inv-card,
.m-qwrap,
.m-ach,
.m-hitem {
  touch-action: manipulation !important;
  -webkit-tap-highlight-color: transparent !important;
  transition:
    transform 210ms var(--m325-ease),
    box-shadow 220ms var(--m325-soft),
    filter 190ms var(--m325-soft),
    border-color 220ms ease !important;
}

button:active:not(:disabled),
.btn:active:not(:disabled),
.card-btn:active:not(:disabled),
.m260-tab:active,
.m260-game-card:active,
.m260-link-row:active,
.m260-gold-btn:active,
.m260-slide-cta:active,
.m288-today-btn:active,
.m288-gf-btn:active,
.m289-qbtn:active,
.u2-g:active,
.u2-chip:active,
.tw-door:active,
.tw-chip:active,
.ar-chip:active,
.bet-chip:active,
.cr-chip:active,
.m-chip:active,
.m-rep:active,
.ps-btn:active:not(:disabled),
.inv-btn-sell:active,
.inv-btn-wd:active {
  transform: scale(0.958) translateY(1.5px) !important;
  filter: brightness(1.08) saturate(1.06) !important;
  box-shadow:
    0 4px 18px rgba(125, 211, 252, 0.24),
    0 0 0 2px rgba(110, 231, 183, 0.2) !important;
}

.m325-air-wave {
  position: fixed;
  width: 24px;
  height: 24px;
  margin: -12px 0 0 -12px;
  border-radius: 50%;
  pointer-events: none;
  z-index: 210;
  background: radial-gradient(
    circle,
    rgba(110, 231, 183, 0.42) 0%,
    rgba(125, 211, 252, 0.2) 52%,
    rgba(196, 181, 253, 0) 76%
  );
  animation: m325WaveOut 460ms var(--m325-soft) forwards;
}

@keyframes m325WaveOut {
  0% { transform: scale(0.4); opacity: 0.9; }
  100% { transform: scale(4.2); opacity: 0; }
}

.m325-step-glow {
  border-color: rgba(110, 231, 183, 0.68) !important;
  box-shadow:
    0 0 20px rgba(110, 231, 183, 0.34),
    0 0 0 1px rgba(125, 211, 252, 0.28) !important;
}

.m325-hot-glow {
  border-color: rgba(254, 240, 138, 0.72) !important;
  box-shadow:
    0 0 24px rgba(254, 240, 138, 0.36),
    0 0 0 1px rgba(196, 181, 253, 0.3) !important;
}

@media (prefers-reduced-motion: reduce) {
  #m325-aurora-layer,
  #m260-top-ava,
  #m260-prof-ava,
  .m260-game-card::after,
  #cr-action::after,
  #tw-start::after,
  #ar-action::after,
  #u2-go::after,
  #m-wspin::after,
  #cr-action,
  #tw-start,
  #ar-action,
  #u2-go,
  #m-wspin,
  #m260-top-plus {
    animation: none !important;
  }
}
</style>

<script>
(function () {
  "use strict";
  if (window.__p325VisualEngine) return;
  window.__p325VisualEngine = 1;

  var TG_BASE = ["https:/", "t.me"].join("/");

  if (!document.getElementById("m325-aurora-layer")) {
    var layer = document.createElement("div");
    layer.id = "m325-aurora-layer";
    document.body.prepend(layer);
  }

  function animateActivePane() {
    var pane = document.querySelector("#m260-shell .m260-pane.act, #m260-shell .m260-pane:not([style*='display: none'])");
    if (!pane) return;
    var items = pane.querySelectorAll(".m260-game-card, .m260-link-row, .m-qwrap, .m-ach, .inv-card, .ps-card");
    for (var i = 0; i < items.length && i < 16; i++) {
      var card = items[i];
      card.classList.remove("m325-enter");
      card.style.setProperty("--m325-delay", (i * 35) + "ms");
      void card.offsetWidth;
      card.classList.add("m325-enter");
    }
  }

  var ac = null;
  var SOUND_BANK = {
    tap:       { f1: 540, f2: 660,  dur: 0.065, wave: "sine",     vol: 0.036 },
    tab:       { f1: 480, f2: 720,  dur: 0.085, wave: "sine",     vol: 0.040 },
    open:      { f1: 420, f2: 680,  dur: 0.110, wave: "triangle", vol: 0.038 },
    close:     { f1: 620, f2: 390,  dur: 0.095, wave: "sine",     vol: 0.032 },
    chip:      { f1: 680, f2: 810,  dur: 0.055, wave: "sine",     vol: 0.032 },
    bet:       { f1: 460, f2: 690,  dur: 0.105, wave: "triangle", vol: 0.048 },
    cancel:    { f1: 520, f2: 340,  dur: 0.110, wave: "sine",     vol: 0.038 },
    cash:      { f1: 660, f2: 1180, dur: 0.210, wave: "triangle", vol: 0.056 },
    door:      { f1: 510, f2: 765,  dur: 0.120, wave: "sine",     vol: 0.046 },
    floorUp:   { f1: 600, f2: 960,  dur: 0.150, wave: "triangle", vol: 0.052 },
    arenaJoin: { f1: 450, f2: 675,  dur: 0.110, wave: "triangle", vol: 0.044 },
    arenaSpin: { f1: 520, f2: 880,  dur: 0.180, wave: "sine",     vol: 0.046 },
    upgPick:   { f1: 640, f2: 790,  dur: 0.065, wave: "sine",     vol: 0.034 },
    upgSpin:   { f1: 390, f2: 780,  dur: 0.180, wave: "sine",     vol: 0.044 },
    caseSpin:  { f1: 350, f2: 700,  dur: 0.190, wave: "triangle", vol: 0.044 },
    reelTick:  { f1: 880, f2: 960,  dur: 0.028, wave: "sine",     vol: 0.024 },
    diceRoll:  { f1: 580, f2: 430,  dur: 0.090, wave: "triangle", vol: 0.042 },
    wheelSpin: { f1: 410, f2: 860,  dur: 0.220, wave: "sine",     vol: 0.046 },
    wheelTick: { f1: 940, f2: 1020, dur: 0.030, wave: "sine",     vol: 0.024 },
    copy:      { f1: 740, f2: 980,  dur: 0.075, wave: "sine",     vol: 0.036 },
    topup:     { f1: 523, f2: 1046, dur: 0.180, wave: "sine",     vol: 0.048 },
    win:       { f1: 587, f2: 1318, dur: 0.240, wave: "triangle", vol: 0.058 },
    err:       { f1: 250, f2: 155,  dur: 0.160, wave: "sine",     vol: 0.045 }
  };

  var lastSfxAt = 0;
  function playTone(name, pitchMul) {
    var nowMs = Date.now();
    if (name !== "wheelTick" && name !== "reelTick" && nowMs - lastSfxAt < 30) return;
    lastSfxAt = nowMs;
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!ac) ac = new AC();
      if (ac.state === "suspended") ac.resume().catch(function () {});
      var spec = SOUND_BANK[name] || SOUND_BANK.tap;
      var mul = pitchMul || 1;
      var t0 = ac.currentTime;
      var osc = ac.createOscillator();
      var gain = ac.createGain();
      osc.type = spec.wave;
      osc.frequency.setValueAtTime(Math.max(55, spec.f1 * mul), t0);
      osc.frequency.exponentialRampToValueAtTime(Math.max(55, spec.f2 * mul), t0 + spec.dur);
      gain.gain.setValueAtTime(0.0001, t0);
      gain.gain.linearRampToValueAtTime(spec.vol, t0 + 0.012);
      gain.gain.exponentialRampToValueAtTime(0.0001, t0 + spec.dur + 0.045);
      osc.connect(gain);
      gain.connect(ac.destination);
      osc.start(t0);
      osc.stop(t0 + spec.dur + 0.055);
    } catch (e) {}
  }

  function playChord(notes) {
    for (var i = 0; i < notes.length; i++) {
      (function (ratio, delayMs) {
        setTimeout(function () { playTone("win", ratio); }, delayMs);
      })(notes[i], i * 65);
    }
  }

  function spawnWave(x, y) {
    if (!x && !y) return;
    var node = document.createElement("span");
    node.className = "m325-air-wave";
    node.style.left = x + "px";
    node.style.top = y + "px";
    document.body.appendChild(node);
    setTimeout(function () {
      if (node.parentNode) node.parentNode.removeChild(node);
    }, 480);
  }

  document.addEventListener("pointerdown", function (ev) {
    spawnWave(ev.clientX, ev.clientY);
  }, { passive: true });

  function getBot() {
    var b = (typeof BOT_USERNAME !== "undefined" && BOT_USERNAME) ? String(BOT_USERNAME) : "MishkaRunGame_bot";
    return b.replace(/^@+/, "");
  }

  function cleanRefUrl() {
    var uid = (typeof myUid === "function") ? String(myUid() || "0") : "0";
    return TG_BASE + "/" + getBot() + "?start=" + uid;
  }

  function fixRefInputs() {
    var good = cleanRefUrl();
    ["m262-ref-link", "rf-link-in"].forEach(function (id) {
      var el = document.getElementById(id);
      if (el && el.value !== good) el.value = good;
    });
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).catch(function () {});
    }
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); } catch (e) {}
    ta.remove();
    return Promise.resolve();
  }

  window.addEventListener("click", function (ev) {
    var el = ev.target && ev.target.closest
      ? ev.target.closest(
          "button, .btn, .card-btn, .m260-tab, .m260-game-card, .m260-link-row, " +
          ".m288-today-btn, .m288-gf-btn, .u2-g, .u2-chip, .tw-door, .tw-chip, " +
          ".ar-chip, .bet-chip, .cr-chip, .m-chip, .m-rep, .ps-btn, .inv-card"
        )
      : null;
    if (!el) return;

    var copyBtn = el.closest("#m262-ref-copy, #rf-copy-btn");
    if (copyBtn) {
      ev.stopImmediatePropagation();
      ev.preventDefault();
      var url = cleanRefUrl();
      fixRefInputs();
      playTone("copy", 1);
      copyText(url).then(function () {
        if (typeof toast === "function") toast("📋 Ссылка скопирована: " + url);
      });
      return;
    }

    var shareBtn = el.closest("#m262-ref-share, #rf-share-btn");
    if (shareBtn) {
      ev.stopImmediatePropagation();
      ev.preventDefault();
      var refUrl = cleanRefUrl();
      var text = "Заходи в Mishka Game 🐻 — Краш, Башня, Арена и Апгрейд! Лови +5 ⭐ по моей ссылке:";
      var shareUrl = TG_BASE + "/share/url?url=" + encodeURIComponent(refUrl) + "&text=" + encodeURIComponent(text);
      playTone("open", 1);
      try {
        tg.openTelegramLink(shareUrl);
      } catch (err) {
        copyText(refUrl);
      }
      return;
    }

    if (el.disabled) return;
    var id = el.id || "";
    if (id === "m-wspin" || id === "m288-t-wheel") {
      playTone("wheelSpin", 1);
      [120, 260, 430, 620, 840].forEach(function (ms, k) {
        setTimeout(function () { playTone("wheelTick", 0.94 + k * 0.04); }, ms);
      });
    } else if (id === "m275-case-spin") {
      playTone("caseSpin", 1);
      [180, 380, 620, 920, 1280, 1720, 2260].forEach(function (ms, k) {
        setTimeout(function () { playTone("reelTick", 1.08 - k * 0.04); }, ms);
      });
    } else if (id === "u2-go") {
      playTone("upgSpin", 1);
    } else if (el.classList.contains("u2-g")) {
      playTone("upgPick", 1);
    } else if (id === "bet-submit" || id === "tw-start" || id === "ar-action") {
      playTone("bet", 1);
    } else if (id === "cr-cancel-v10") {
      playTone("cancel", 1);
    } else if (id === "cr-action" || id === "tw-cash") {
      playTone("cash", 1);
    } else if (id === "m-dice-go") {
      playTone("diceRoll", 1);
      setTimeout(function () { playTone("diceRoll", 1.18); }, 110);
    } else if (id === "m260-top-plus") {
      playTone("topup", 1);
    } else if (el.classList.contains("tw-door")) {
      playTone("door", 1);
    } else if (el.classList.contains("close-modal") || el.classList.contains("m-close") || id === "m275-case-close") {
      playTone("close", 1);
    } else if (el.classList.contains("m260-tab")) {
      playTone("tab", 1);
      setTimeout(animateActivePane, 30);
    } else if (el.classList.contains("m260-game-card") || id === "m288-t-quest" || id === "m-q-btn") {
      playTone("open", 1.06);
    } else if (
      el.classList.contains("bet-chip") ||
      el.classList.contains("ar-chip") ||
      el.classList.contains("tw-chip") ||
      el.classList.contains("u2-chip") ||
      el.classList.contains("m-chip") ||
      el.classList.contains("cr-chip")
    ) {
      playTone("chip", 1);
    } else {
      playTone("tap", 1);
    }
  }, true);

  if (typeof window.toast === "function" && !window.toast.__m325) {
    var origToast = window.toast;
    var wrappedToast = function (msg, isErr) {
      var s = String(msg || "");
      if (isErr) {
        playTone("err", 1);
      } else if (
        s.indexOf("Задание") >= 0 ||
        s.indexOf("Финиш дня") >= 0 ||
        s.indexOf("Достижение") >= 0 ||
        s.indexOf("Забрал") >= 0 ||
        s.indexOf("Победа") >= 0 ||
        s.indexOf("Выпало") >= 0 ||
        s.indexOf("Выигран") >= 0
      ) {
        playChord([1.0, 1.25, 1.5]);
      }
      return origToast.apply(this, arguments);
    };
    wrappedToast.__m325 = 1;
    window.toast = wrappedToast;
  }

  if (typeof window.fetch === "function" && !window.fetch.__m325) {
    var prevFetch = window.fetch;
    var wrappedFetch = function (url, opts) {
      if (String(url || "").indexOf("/api/sync") >= 0 && opts && typeof opts.body === "string") {
        try {
          var body = JSON.parse(opts.body);
          if (typeof state !== "undefined" && state && Array.isArray(state.inv)) {
            body.gifts = state.inv.map(function (x) {
              return (x && typeof x === "object") ? String(x.g || x.id || "") : String(x || "");
            }).filter(Boolean);
          }
          opts = Object.assign({}, opts, { body: JSON.stringify(body) });
        } catch (e) {}
      }
      return prevFetch.call(this, url, opts);
    };
    wrappedFetch.__m325 = 1;
    window.fetch = wrappedFetch;
  }

  var lastCrashMile = 0;
  var lastTowerFloor = 0;
  var lastArenaCount = 0;
  var lastArenaResOpen = false;
  var lastUpgWinOpen = false;
  var lastQuestsDone = 0;

  function stepMonitor() {
    if (document.hidden) return;
    fixRefInputs();

    if (typeof isCrash !== "undefined" && isCrash && typeof crPhase !== "undefined" && crPhase === "fly") {
      var mv = Math.floor(Number(crMult) || 1);
      if ((mv === 2 || mv === 3 || mv === 5 || mv === 10) && mv !== lastCrashMile) {
        lastCrashMile = mv;
        playTone("chip", 1 + Math.min(0.55, mv * 0.05));
      }
    } else {
      lastCrashMile = 0;
    }

    var twScr = document.getElementById("tower-screen");
    if (twScr && twScr.style.display && twScr.style.display !== "none") {
      var curFloor = (typeof twGame !== "undefined" && twGame) ? Number(twGame.floor || 0) : 0;
      if (curFloor > lastTowerFloor) {
        playTone("floorUp", 1 + Math.min(0.45, curFloor * 0.05));
      }
      lastTowerFloor = curFloor;
      var floors = twScr.querySelectorAll(".tw-floor");
      for (var fi = 0; fi < floors.length; fi++) {
        floors[fi].classList.toggle("m325-step-glow", floors[fi].classList.contains("cur") && curFloor > 0);
      }
    } else {
      lastTowerFloor = 0;
    }

    var arScr = document.getElementById("arena-screen");
    if (arScr && arScr.style.display && arScr.style.display !== "none") {
      var pRows = arScr.querySelectorAll("#ap-list .ap-row");
      if (pRows.length > lastArenaCount && lastArenaCount > 0) {
        playTone("arenaJoin", 1 + Math.min(0.25, pRows.length * 0.06));
      }
      lastArenaCount = pRows.length;
      for (var ai = 0; ai < pRows.length; ai++) {
        pRows[ai].classList.toggle("m325-step-glow", pRows[ai].classList.contains("mine"));
      }
      var arPanel = document.getElementById("ar-panel");
      if (arPanel) {
        arPanel.classList.toggle("m325-hot-glow", pRows.length >= 2);
      }
      var arRes = document.getElementById("ar-res");
      var arResOpen = !!(arRes && arRes.style.display && arRes.style.display !== "none");
      if (arResOpen && !lastArenaResOpen) {
        playTone("arenaSpin", 1.15);
      }
      lastArenaResOpen = arResOpen;
    } else {
      lastArenaCount = 0;
      lastArenaResOpen = false;
    }

    var ringWrap = document.getElementById("u2-ringwrap");
    var upgScr = document.getElementById("upg2-screen");
    if (ringWrap && upgScr) {
      ringWrap.classList.toggle("m325-hot-glow", upgScr.classList.contains("rolling"));
    }
    var u2Win = document.getElementById("u2-win");
    var u2WinOpen = !!(u2Win && u2Win.style.display && u2Win.style.display !== "none");
    if (u2WinOpen && !lastUpgWinOpen) {
      playChord([1.0, 1.25, 1.5]);
    }
    lastUpgWinOpen = u2WinOpen;

    var reelWrap = document.getElementById("m275-reel-wrap");
    var spinBtn = document.getElementById("m275-case-spin");
    if (reelWrap && spinBtn) {
      reelWrap.classList.toggle("m325-hot-glow", !!spinBtn.disabled);
    }

    var wBtn = document.getElementById("m-wspin");
    if (wBtn) {
      wBtn.classList.toggle("m325-step-glow", !wBtn.disabled);
    }
    var qCards = document.querySelectorAll("#m-q-list .m-qwrap");
    var doneCount = 0;
    for (var qi = 0; qi < qCards.length; qi++) {
      var done = (qCards[qi].textContent || "").indexOf("✓") >= 0;
      if (done) doneCount++;
      qCards[qi].classList.toggle("m325-step-glow", done);
    }
    if (doneCount > lastQuestsDone && lastQuestsDone > 0) {
      playChord([1.0, 1.25, 1.5]);
    }
    lastQuestsDone = doneCount;

    var sheets = document.querySelectorAll('[id$="-sheet"]');
    for (var si = 0; si < sheets.length; si++) {
      var sh = sheets[si];
      var parent = sh.parentElement;
      if (parent && parent.style.display && parent.style.display !== "none") {
        if (sh.style.opacity === "0") sh.style.opacity = "";
        if (sh.style.transform && sh.style.transform.indexOf("115%") >= 0) {
          sh.style.transform = "";
        }
      }
    }
  }

  animateActivePane();
  stepMonitor();
  setInterval(stepMonitor, 350);
})();
</script>
<!-- ===== /ПАКЕТ 325 ===== -->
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
        r"<!-- ===== ПАКЕТ 32[12345][\s\S]*?<!-- ===== /ПАКЕТ 32[12345] ===== -->\s*",
        "",
        text,
    )
    if "</body>" not in text:
        raise RuntimeError("Не найден тег </body>")
    text = text.replace("</body>", PACK_325 + "</body>", 1)
    verify_js(text)
    idx.write_text(text, encoding="utf-8")
    print(f"index.html обновлён: Пакет 325 ({len(text)} байт)")
    patch_bot(root / "bot.py")


if __name__ == "__main__":
    main()
