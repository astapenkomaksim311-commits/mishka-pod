import py_compile
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

SLASH = chr(47)
TME_BASE = "https:" + SLASH * 2 + "t.me"

AMVERA_SINGLETON = """meta:
  environment: python
  toolchain:
    name: pip
    version: 3.11
build:
  requirementsPath: requirements.txt
  useCache: true
run:
  scriptName: bot.py
  command: null
  persistenceMount: /data
  containerPort: 8080
  russianTrustedCa: false
  singleton: true
  zeroDowntime: false
"""

CONFLICT_CRASH_PKGS = (312, 313, 315, 316, 317, 318, 319, 320)

OLD_GUARD_RE = re.compile(
    r'<style id="m-(?:perf-guard-v\d+|clean-crash-v\d+)">[\s\S]*?</script>\s*',
    flags=re.IGNORECASE,
)

CLEAN_CRASH_MARKER = 'id="m-clean-crash-v10"'
CLEAN_CRASH_BLOCK = """<style id="m-clean-crash-v10">
*, *::before, *::after {
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
}
body.m-tab-hidden *,
body.m-tab-hidden *::before,
body.m-tab-hidden *::after {
  animation-play-state: paused !important;
  transition: none !important;
}
#m314-gift-layer,
#m312-chips-bar > button,
#m313-chips-bar > button,
#m316-chips-bar > button,
#cr179-mood,
.fly-star {
  display: none !important;
}
#crash-screen {
  background: radial-gradient(ellipse at 50% 0%, #122244 0%, #091124 56%, #050914 100%) !important;
  gap: 8px !important;
  padding: calc(10px + env(safe-area-inset-top)) 12px calc(12px + env(safe-area-inset-bottom)) !important;
}
#cr-cvwrap {
  position: relative !important;
  width: 100% !important;
  height: 35vh !important;
  min-height: 225px !important;
  border-radius: 22px !important;
  border: 1px solid rgba(148, 163, 184, 0.24) !important;
  background: #070d1d !important;
  overflow: hidden !important;
}
#cr-mult {
  display: block !important;
  opacity: 1 !important;
  top: 6% !important;
  font-size: 42px !important;
  font-weight: 900 !important;
  font-variant-numeric: tabular-nums !important;
  z-index: 4 !important;
}
#cr-win {
  display: block !important;
  top: calc(6% + 46px) !important;
  bottom: auto !important;
  font-size: 13px !important;
  font-weight: 800 !important;
  color: #86efac !important;
  z-index: 4 !important;
}
#cr-chips {
  display: flex !important;
  align-items: center !important;
  gap: 6px !important;
  min-height: 32px !important;
  overflow-x: auto !important;
  overflow-y: hidden !important;
  scrollbar-width: none !important;
  padding: 2px 4px !important;
}
#cr-chips::-webkit-scrollbar {
  display: none !important;
}
#cr-chips .cr-chip {
  flex-shrink: 0 !important;
  height: 28px !important;
  padding: 0 11px !important;
  border-radius: 99px !important;
  font-size: 12px !important;
  font-weight: 800 !important;
  font-variant-numeric: tabular-nums !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  cursor: pointer !important;
}
#cr-chips .cr-chip.hot {
  color: var(--c-fg, #38bdf8) !important;
  background: var(--c-bg, rgba(14, 116, 144, 0.34)) !important;
  border: 1.5px solid var(--c-fg, #38bdf8) !important;
  box-shadow: 0 0 12px var(--c-bg, rgba(56, 189, 248, 0.35)) !important;
}
#cr-slots-v10 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
  width: 100%;
}
.cr-slot-btn {
  height: 34px;
  border-radius: 12px;
  border: 1px solid rgba(148, 163, 184, 0.25);
  background: rgba(15, 23, 42, 0.85);
  color: #cbd5e1;
  font-size: 12px;
  font-weight: 800;
}
.cr-slot-btn.act {
  border-color: #38bdf8;
  background: rgba(14, 116, 144, 0.32);
  color: #f8fafc;
}
#cr-cancel-v10 {
  display: none;
  width: 100%;
  padding: 10px;
  border-radius: 14px;
  border: 1px solid rgba(251, 113, 133, 0.48);
  background: rgba(159, 18, 57, 0.36);
  color: #fecdd3;
  font-size: 13px;
  font-weight: 800;
}
#cr-cancel-v10.show {
  display: block;
}
#cr-proof-modal {
  position: fixed;
  inset: 0;
  z-index: 98;
  display: none;
  align-items: center;
  justify-content: center;
  padding: 16px;
  background: rgba(4, 8, 20, 0.86);
}
#cr-proof-card {
  width: 100%;
  max-width: 360px;
  border-radius: 20px;
  border: 1px solid rgba(56, 189, 248, 0.38);
  background: #0d172e;
  color: #e2e8f0;
  padding: 16px;
  font-size: 12px;
  line-height: 1.45;
  word-break: break-all;
}
#cr-proof-card h4 {
  margin: 0 0 8px;
  font-size: 15px;
  color: #7dd3fc;
}
#cr-proof-close {
  margin-top: 12px;
  width: 100%;
  padding: 10px;
  border-radius: 12px;
  border: none;
  background: #1e293b;
  color: #f8fafc;
  font-weight: 800;
}
</style>
<script id="m-clean-crash-v10-js">
(function () {
  "use strict";
  if (window.__mCleanCrashV10) return;
  window.__mCleanCrashV10 = 1;

  var SPEED_K = 0.085;
  window.__crMultFromT = function (t) {
    var s = Math.max(0, Number(t) || 0) / 1000;
    var m = Math.exp(SPEED_K * s);
    return m >= 25.0 ? 25.0 : Math.floor((m + 1e-9) * 100) / 100;
  };

  function syncHidden() {
    if (document.body) {
      document.body.classList.toggle("m-tab-hidden", !!document.hidden);
    }
  }
  document.addEventListener("visibilitychange", syncHidden, { passive: true });
  syncHidden();

  function chipColors(val) {
    if (val < 2) return { fg: "#38bdf8", bg: "rgba(14, 116, 144, 0.28)", bd: "rgba(56, 189, 248, 0.45)" };
    if (val < 5) return { fg: "#4ade80", bg: "rgba(21, 128, 61, 0.28)", bd: "rgba(74, 222, 128, 0.45)" };
    if (val < 10) return { fg: "#fb923c", bg: "rgba(194, 65, 12, 0.28)", bd: "rgba(251, 146, 60, 0.45)" };
    return { fg: "#facc15", bg: "rgba(161, 98, 7, 0.30)", bd: "rgba(250, 204, 21, 0.50)" };
  }

  var activeSlot = 0;
  var mySlots = { 0: null, 1: null };
  var exactByRound = {};
  var proofsByIdx = {};
  var histIdxList = [];
  var prevCrashX = 0;

  function ensureControls() {
    var actionBtn = document.getElementById("cr-action");
    if (!actionBtn || !actionBtn.parentNode) return;

    if (!document.getElementById("cr-slots-v10")) {
      var bar = document.createElement("div");
      bar.id = "cr-slots-v10";
      bar.innerHTML =
        '<button type="button" class="cr-slot-btn act" data-slot="0">Слот 1: свободно</button>' +
        '<button type="button" class="cr-slot-btn" data-slot="1">Слот 2: свободно</button>';
      bar.addEventListener("click", function (ev) {
        var btn = ev.target && ev.target.closest ? ev.target.closest("[data-slot]") : null;
        if (!btn) return;
        activeSlot = Number(btn.getAttribute("data-slot")) === 1 ? 1 : 0;
        syncSlotUi();
      });
      actionBtn.parentNode.insertBefore(bar, actionBtn);
    }

    if (!document.getElementById("cr-cancel-v10")) {
      var cBtn = document.createElement("button");
      cBtn.type = "button";
      cBtn.id = "cr-cancel-v10";
      cBtn.textContent = "Отменить ставку до взлёта";
      cBtn.addEventListener("click", function () {
        if (typeof apiPost !== "function") return;
        apiPost("/api/crash/cancel", {
          initData: (typeof tg !== "undefined" && tg.initData) ? tg.initData : "",
          slot: activeSlot
        }).then(function (r) {
          if (r && r.ok) {
            mySlots[activeSlot] = null;
            if (r.stars != null && typeof state !== "undefined") {
              state.stars = r.stars;
              if (typeof saveState === "function") saveState();
            }
            if (typeof toast === "function") toast("Ставка отменена, звёзды возвращены");
            syncSlotUi();
          } else if (typeof toast === "function") {
            toast("Отмена недоступна", true);
          }
        }).catch(function () {});
      });
      actionBtn.insertAdjacentElement("afterend", cBtn);
    }

    if (!document.getElementById("cr-proof-modal")) {
      var pm = document.createElement("div");
      pm.id = "cr-proof-modal";
      pm.innerHTML =
        '<div id="cr-proof-card">' +
          '<h4>Проверка честности раунда</h4>' +
          '<div id="cr-proof-body"></div>' +
          '<button type="button" id="cr-proof-close">Закрыть</button>' +
        '</div>';
      pm.addEventListener("click", function (ev) {
        if (ev.target === pm || (ev.target && ev.target.id === "cr-proof-close")) {
          pm.style.display = "none";
        }
      });
      document.body.appendChild(pm);
    }
  }

  function syncSlotUi() {
    var btns = document.querySelectorAll("#cr-slots-v10 .cr-slot-btn");
    for (var i = 0; i < btns.length; i++) {
      var s = Number(btns[i].getAttribute("data-slot")) === 1 ? 1 : 0;
      var info = mySlots[s];
      btns[i].classList.toggle("act", s === activeSlot);
      if (!info) {
        btns[i].textContent = "Слот " + (s + 1) + ": свободно";
      } else if (info.cash) {
        btns[i].textContent = "Слот " + (s + 1) + ": ✓ " + Number(info.mult || 1).toFixed(2) + "x";
      } else {
        btns[i].textContent = "Слот " + (s + 1) + ": " + info.amt + " ⭐";
      }
    }
    var cur = mySlots[activeSlot];
    if (typeof crPlaced !== "undefined") window.crPlaced = !!cur;
    if (typeof crBet !== "undefined") window.crBet = cur ? Number(cur.amt || 0) : 0;
    if (typeof crCashed !== "undefined") window.crCashed = !!(cur && cur.cash);
    if (typeof crFrozen !== "undefined") window.crFrozen = (cur && cur.cash) ? Number(cur.mult || 0) : 0;

    var cBtn = document.getElementById("cr-cancel-v10");
    if (cBtn) {
      var canCancel = (typeof crPhase !== "undefined" && crPhase === "bet" && cur && !cur.cash);
      cBtn.classList.toggle("show", !!canCancel);
    }
  }

  var prevFetch10 = window.fetch;
  if (typeof prevFetch10 === "function" && !prevFetch10.__v10) {
    var wrappedFetch10 = function (url, opts) {
      var u = String(url || "");
      if ((u.indexOf("/api/crash/bet") >= 0 || u.indexOf("/api/crash/cashout") >= 0) && opts && typeof opts.body === "string") {
        try {
          var body = JSON.parse(opts.body);
          if (body && body.slot == null) body.slot = activeSlot;
          opts = Object.assign({}, opts, { body: JSON.stringify(body) });
        } catch (e) {}
      }
      var pr = prevFetch10.call(this, url, opts);
      if (u.indexOf("/api/crash/state") >= 0) {
        pr.then(function (resp) {
          if (!resp || typeof resp.clone !== "function") return;
          resp.clone().json().then(function (d) {
            if (!d || !d.ok) return;
            if (d.lastIdx != null && Number(d.lastMult) >= 1.0 && Number(d.lastMult) <= 25.0) {
              var exact = Math.round(Number(d.lastMult) * 100) / 100;
              exactByRound[Number(d.lastIdx)] = exact;
              prevCrashX = exact;
              if (typeof crBoomAnim !== "undefined" && crBoomAnim > 0 && Number(crBoomedIdx) === Number(d.lastIdx)) {
                window.crBoomX = exact;
              }
            }
            if (Array.isArray(d.proofs)) {
              histIdxList = d.proofs.map(function (p) {
                proofsByIdx[p.idx] = p;
                return p.idx;
              });
            }
            if (Array.isArray(d.mySlots)) {
              mySlots = { 0: d.mySlots[0] || null, 1: d.mySlots[1] || null };
            } else {
              mySlots = { 0: d.me || null, 1: null };
            }
            ensureControls();
            syncSlotUi();
          }).catch(function () {});
        }).catch(function () {});
      }
      return pr;
    };
    wrappedFetch10.__v10 = 1;
    window.fetch = wrappedFetch10;
  }

  var lastHistSig = "";
  window.renderChips = function (arr) {
    ensureControls();
    var box = document.getElementById("cr-chips");
    if (!box || !Array.isArray(arr)) return;
    var clean = [];
    for (var i = 0; i < arr.length && clean.length < 20; i++) {
      clean.push(Math.max(1.0, Math.round((Number(arr[i]) || 1.0) * 100) / 100));
    }
    var sig = clean.map(function (x) { return x.toFixed(2); }).join("|");
    if (sig === lastHistSig && box.children.length > 0) return;
    lastHistSig = sig;
    box.innerHTML = clean.map(function (v, idx) {
      var c = chipColors(v);
      var rIdx = histIdxList[idx] != null ? histIdxList[idx] : "";
      return (
        '<span class="cr-chip' + (idx === 0 ? " hot" : "") + '" data-ridx="' + rIdx + '" ' +
        'style="--c-fg:' + c.fg + ';--c-bg:' + c.bg + ';color:' + c.fg + ';background:' + c.bg + ';border:1px solid ' + c.bd + '">' +
        v.toFixed(2) + "x</span>"
      );
    }).join("");
  };

  document.addEventListener("click", function (ev) {
    var chip = ev.target && ev.target.closest ? ev.target.closest("#cr-chips .cr-chip") : null;
    if (!chip) return;
    var rIdx = chip.getAttribute("data-ridx");
    var pf = rIdx ? proofsByIdx[rIdx] : null;
    var modal = document.getElementById("cr-proof-modal");
    var body = document.getElementById("cr-proof-body");
    if (!modal || !body) return;
    if (pf) {
      body.innerHTML =
        "<b>Раунд:</b> #" + pf.idx +
        "<br><b>Исход:</b> " + Number(pf.mult).toFixed(2) + "x" +
        "<br><b>Метка HMAC:</b> " + pf.tag +
        "<br><b>HMAC-SHA256:</b><br>" + pf.digest;
    } else {
      body.textContent = "Данные проверки для этого раунда ещё загружаются.";
    }
    modal.style.display = "flex";
  });

  var boomAt10 = 0;
  var boomSparks = [];
  function spawnBurst(x, y) {
    boomAt10 = Date.now();
    boomSparks = [];
    var cols = ["#ffffff", "#fde047", "#fb923c", "#fb7185", "#38bdf8"];
    for (var i = 0; i < 28; i++) {
      var a = (Math.PI * 2 * i) / 28 + (Math.random() - 0.5) * 0.2;
      var sp = 60 + Math.random() * 140;
      boomSparks.push({ x: x, y: y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - 18, r: 1.8 + Math.random() * 2.2, c: cols[i % cols.length] });
    }
  }

  var origTriggerBoom = window.triggerBoom;
  window.triggerBoom = function (x, roundIdx, px, py) {
    var exact = Number(x || 1.01);
    if (roundIdx != null && exactByRound[Number(roundIdx)] != null) {
      exact = exactByRound[Number(roundIdx)];
    }
    if (exact >= 25.0 && typeof crMult !== "undefined" && Number(crMult) >= 1.0 && Number(crMult) < 25.0) {
      exact = Number(crMult);
    }
    exact = Math.round(exact * 100) / 100;
    spawnBurst(px != null ? px : (window.crRocketX || 80), py != null ? py : (window.crRocketY || 180));
    if (typeof origTriggerBoom === "function") {
      return origTriggerBoom.call(this, exact, roundIdx, px, py);
    }
  };

  function drawModernRocket(c, x, y, ang, tSec, col) {
    c.save();
    c.translate(x, y);
    c.rotate(ang);

    var fl = 20 + Math.sin(tSec * 38) * 5;
    var fg = c.createLinearGradient(-15, 0, -15 - fl, 0);
    fg.addColorStop(0, "#ffffff");
    fg.addColorStop(0.35, "#fde047");
    fg.addColorStop(0.75, col);
    fg.addColorStop(1, "rgba(56, 189, 248, 0)");
    c.fillStyle = fg;
    c.beginPath();
    c.moveTo(-14, -5.5);
    c.quadraticCurveTo(-15 - fl * 0.65, 0, -15 - fl, 0);
    c.quadraticCurveTo(-15 - fl * 0.65, 0, -14, 5.5);
    c.closePath();
    c.fill();

    c.fillStyle = "#f43f5e";
    c.beginPath();
    c.moveTo(-5, -6);
    c.lineTo(-16, -15);
    c.lineTo(-13, -4);
    c.closePath();
    c.fill();
    c.beginPath();
    c.moveTo(-5, 6);
    c.lineTo(-16, 15);
    c.lineTo(-13, 4);
    c.closePath();
    c.fill();

    var hull = c.createLinearGradient(0, -10, 0, 10);
    hull.addColorStop(0, "#ffffff");
    hull.addColorStop(0.55, "#e2e8f0");
    hull.addColorStop(1, "#94a3b8");
    c.fillStyle = hull;
    c.beginPath();
    c.moveTo(-14, -7.5);
    c.quadraticCurveTo(6, -10.5, 22, 0);
    c.quadraticCurveTo(6, 10.5, -14, 7.5);
    c.closePath();
    c.fill();

    c.fillStyle = col;
    c.beginPath();
    c.moveTo(13, -5);
    c.quadraticCurveTo(21, -1.5, 25, 0);
    c.quadraticCurveTo(21, 1.5, 13, 5);
    c.closePath();
    c.fill();

    c.fillStyle = "#0f172a";
    c.beginPath();
    c.arc(2.5, 0, 4, 0, Math.PI * 2);
    c.fill();
    c.strokeStyle = col;
    c.lineWidth = 1.6;
    c.stroke();
    c.restore();
  }

  window.drawCrash = function () {
    var c = (typeof cctx !== "undefined") ? cctx : null;
    if (!c) return;
    ensureControls();

    var wrap = document.getElementById("cr-cvwrap");
    var w = (wrap && wrap.clientWidth) || (typeof cW !== "undefined" && cW) || 340;
    var h = (wrap && wrap.clientHeight) || (typeof cH !== "undefined" && cH) || 240;
    var now = Date.now();
    var tSec = now / 1000;
    var boomed = (typeof crBoomAnim !== "undefined" && crBoomAnim > 0);
    var flying = (typeof crPhase !== "undefined" && crPhase === "fly" && !boomed);
    var mVal = Math.max(1.0, Number(boomed ? crBoomX : (flying ? crMult : 1.0)) || 1.0);
    var pal = chipColors(mVal);

    c.clearRect(0, 0, w, h);
    var bg = c.createRadialGradient(w * 0.55, h * 0.15, 10, w * 0.5, h * 0.6, Math.max(w, h));
    bg.addColorStop(0, boomed ? "#261224" : "#102145");
    bg.addColorStop(1, "#070d1c");
    c.fillStyle = bg;
    c.fillRect(0, 0, w, h);

    var topScale = Math.max(2.0, mVal * 1.25);
    var padL = 44;
    var padR = 18;
    var padT = 22;
    var padB = 26;
    var gx2 = w - padR;
    var gy2 = h - padB;

    c.font = "700 11px Segoe UI, sans-serif";
    c.textAlign = "right";
    c.textBaseline = "middle";
    [1.0, 1 + (topScale - 1) / 2, topScale].forEach(function (lv, idx) {
      var y = idx === 0 ? gy2 : (idx === 1 ? (padT + gy2) / 2 : padT);
      c.strokeStyle = "rgba(148, 163, 184, 0.16)";
      c.lineWidth = 1;
      c.setLineDash([4, 4]);
      c.beginPath();
      c.moveTo(padL, y);
      c.lineTo(gx2, y);
      c.stroke();
      c.setLineDash([]);
      c.fillStyle = "rgba(203, 213, 225, 0.78)";
      c.fillText(lv.toFixed(1) + "x", padL - 6, y);
    });

    if (prevCrashX > 1.01 && prevCrashX <= topScale) {
      var pyPrev = gy2 - (gy2 - padT) * Math.min(0.92, (prevCrashX - 1) / (topScale - 1));
      c.strokeStyle = "rgba(224, 242, 254, 0.28)";
      c.lineWidth = 1;
      c.setLineDash([3, 5]);
      c.beginPath();
      c.moveTo(padL, pyPrev);
      c.lineTo(gx2, pyPrev);
      c.stroke();
      c.setLineDash([]);
    }

    var activeBet = mySlots[activeSlot];
    if (activeBet && activeBet.auto && Number(activeBet.auto) > 1.01 && Number(activeBet.auto) <= topScale) {
      var autoVal = Number(activeBet.auto);
      var ay = gy2 - (gy2 - padT) * Math.min(0.92, (autoVal - 1) / (topScale - 1));
      c.strokeStyle = (activeBet.cash || mVal >= autoVal) ? "rgba(74, 222, 128, 0.85)" : "rgba(250, 204, 21, 0.78)";
      c.lineWidth = 1.4;
      c.setLineDash([6, 4]);
      c.beginPath();
      c.moveTo(padL, ay);
      c.lineTo(gx2, ay);
      c.stroke();
      c.setLineDash([]);
    }

    var prog = (flying || boomed) ? Math.min(1, Math.log(Math.max(1.0, mVal)) / Math.log(25)) : 0;
    var ratioY = (flying || boomed) ? Math.min(0.62, Math.max(0, (mVal - 1) / (topScale - 1))) : 0;
    var sx = padL + 4;
    var sy = gy2;
    var ex = sx + (gx2 - sx - 20) * (0.04 + 0.92 * prog);
    var ey = gy2 - (gy2 - padT) * ratioY;
    var cx = sx + (ex - sx) * 0.6;
    var cy = sy - (sy - ey) * 0.12;
    var lineCol = boomed ? "#fb7185" : pal.fg;

    window.crRocketX = ex;
    window.crRocketY = ey;

    if (flying || boomed) {
      var fill = c.createLinearGradient(0, ey, 0, sy);
      fill.addColorStop(0, boomed ? "rgba(251, 113, 133, 0.28)" : pal.bg);
      fill.addColorStop(1, "rgba(7, 13, 28, 0)");
      c.fillStyle = fill;
      c.beginPath();
      c.moveTo(sx, sy);
      c.quadraticCurveTo(cx, cy, ex, ey);
      c.lineTo(ex, sy);
      c.closePath();
      c.fill();

      c.strokeStyle = lineCol;
      c.lineWidth = 3.8;
      c.lineCap = "round";
      c.beginPath();
      c.moveTo(sx, sy);
      c.quadraticCurveTo(cx, cy, ex, ey);
      c.stroke();
    }

    if (flying) {
      drawModernRocket(c, ex, ey, Math.atan2(ey - cy, ex - cx), tSec, lineCol);
    } else if (boomed && boomAt10 > 0) {
      var el = (now - boomAt10) / 1000;
      if (el >= 0 && el < 0.55) {
        var fade = 1 - el / 0.55;
        c.save();
        c.globalAlpha = fade;
        for (var k = 0; k < boomSparks.length; k++) {
          var sp = boomSparks[k];
          c.fillStyle = sp.c;
          c.beginPath();
          c.arc(sp.x + sp.vx * el, sp.y + sp.vy * el + 130 * el * el, sp.r * fade, 0, Math.PI * 2);
          c.fill();
        }
        c.restore();
      }
    }

    var mEl = document.getElementById("cr-mult");
    if (mEl) {
      var centerCol = boomed ? pal.fg : (flying ? pal.fg : "#f8fafc");
      mEl.style.setProperty("color", centerCol, "important");
      mEl.style.setProperty("text-shadow", "0 0 22px " + pal.bg, "important");
      if (boomed || flying) {
        mEl.textContent = mVal.toFixed(2) + "x";
      }
    }
  };
})();
</script>
"""

BOT_CRASH_HELPERS = """# ===== CRASH_V10_SLOTS_AND_PROOF =====
def cr_proof_of(idx):
    tag = f"round_v2:{idx}"
    digest = hmac.new(CRASH_SECRET.encode(), tag.encode(), hashlib.sha256).hexdigest()
    return {"idx": idx, "mult": cr_mult_of(idx), "tag": tag, "digest": digest}


def cr_iter_bets(rd):
    for key, b in (rd or {}).items():
        if isinstance(b, dict) and "amt" in b:
            yield str(key), 0, b
        elif isinstance(b, dict):
            for s_key, item in b.items():
                if isinstance(item, dict) and "amt" in item:
                    try:
                        slot_num = int(s_key)
                    except Exception:
                        slot_num = 0
                    yield str(key), slot_num, item
# ===== /CRASH_V10_SLOTS_AND_PROOF =====
"""

BOT_CRASH_ENDPOINTS = '''            elif self.path.startswith("/api/crash/cancel"):
                user = validate_init_data(data.get("initData", ""))
                if not user:
                    self._reply(401, b'{"ok": false, "error": "auth"}')
                    return
                uid = str(user.get("id", ""))
                try:
                    slot = 1 if int(data.get("slot") or 0) == 1 else 0
                except Exception:
                    slot = 0
                ms = int(time.time() * 1000)
                idx, ph, _t, left, _prev = cr_phase(ms)
                if ph != "bet" or left < 300:
                    self._reply(200, b'{"ok": false, "error": "closed"}')
                    return
                with LOCK:
                    rd = CRASH_BETS.get(idx) or {}
                    entry = rd.get(uid)
                    removed = None
                    if isinstance(entry, dict) and "amt" in entry and slot == 0:
                        removed = rd.pop(uid, None)
                    elif isinstance(entry, dict) and str(slot) in entry:
                        removed = entry.pop(str(slot), None)
                        if not entry:
                            rd.pop(uid, None)
                    if not removed or removed.get("cash") is not None:
                        self._reply(200, b'{"ok": false, "error": "nobet"}')
                        return
                    me = PLAYERS.get(uid)
                    if not me:
                        self._reply(200, b'{"ok": false, "error": "nouser"}')
                        return
                    me["stars"] = int(me.get("stars", 0) or 0) + int(removed["amt"])
                    me["ts"] = time.time()
                    save_players()
                    stars = me["stars"]
                self._reply(200, json.dumps({"ok": True, "stars": stars, "slot": slot}).encode("utf-8"))

            elif self.path.startswith("/api/crash/bet"):
                user = validate_init_data(data.get("initData", ""))
                if not user:
                    self._reply(401, b'{"ok": false, "error": "auth"}')
                    return
                uid = str(user.get("id", ""))
                try:
                    slot = 1 if int(data.get("slot") or 0) == 1 else 0
                except Exception:
                    slot = 0
                ms = int(time.time() * 1000)
                idx, ph, t, left, _prev = cr_phase(ms)
                if ph != "bet" or left < 300:
                    self._reply(200, b'{"ok": false, "error": "closed"}')
                    return
                try:
                    amt = int(data.get("amount") or 0)
                except Exception:
                    amt = 0
                if amt < CRASH_MIN_AMT or amt > CRASH_MAX_AMT:
                    self._reply(200, b'{"ok": false, "error": "range"}')
                    return
                auto = data.get("auto")
                if auto is not None:
                    try:
                        auto = round(max(1.10, min(CRASH_AUTO_MAX, float(auto))), 2)
                    except Exception:
                        auto = None
                with LOCK:
                    me = PLAYERS.get(uid)
                    if not me:
                        self._reply(200, b'{"ok": false, "error": "nouser"}')
                        return
                    if int(me.get("stars", 0) or 0) < amt:
                        self._reply(200, b'{"ok": false, "error": "stars"}')
                        return
                    rd = CRASH_BETS.setdefault(idx, {})
                    cur_entry = rd.get(uid)
                    if isinstance(cur_entry, dict) and "amt" in cur_entry:
                        cur_entry = {"0": cur_entry}
                        rd[uid] = cur_entry
                    elif not isinstance(cur_entry, dict):
                        cur_entry = {}
                        rd[uid] = cur_entry
                    if str(slot) in cur_entry:
                        self._reply(200, b'{"ok": false, "error": "already"}')
                        return
                    me["stars"] = int(me.get("stars", 0) or 0) - amt
                    cur_entry[str(slot)] = {"name": display_name(user), "amt": amt, "auto": auto, "cash": None}
                    qprog(uid, "crash", 1)
                    save_players()
                    stars = me["stars"]
                self._reply(200, json.dumps({"ok": True, "stars": stars, "slot": slot}).encode("utf-8"))

            elif self.path.startswith("/api/crash/cashout"):
                user = validate_init_data(data.get("initData", ""))
                if not user:
                    self._reply(401, b'{"ok": false, "error": "auth"}')
                    return
                uid = str(user.get("id", ""))
                try:
                    slot = 1 if int(data.get("slot") or 0) == 1 else 0
                except Exception:
                    slot = 0
                ms = int(time.time() * 1000)
                idx, ph, t, left, _prev = cr_phase(ms)
                try:
                    ridx = int(data.get("idx") or 0)
                except Exception:
                    ridx = idx
                if (ph != "fly" or ridx != idx) and ridx == idx - 1:
                    _, ph_grace, t_grace, _, _ = cr_phase(ms - 250)
                    if ph_grace == "fly":
                        ms = ms - 250
                        idx, ph, t = ridx, "fly", t_grace
                if ph != "fly" or ridx != idx:
                    self._reply(200, b'{"ok": false, "error": "closed"}')
                    return
                m = cr_mult_at(ms)
                fed_crash = None
                with LOCK:
                    rd = CRASH_BETS.get(idx)
                    raw_entry = rd.get(uid) if rd else None
                    if isinstance(raw_entry, dict) and "amt" in raw_entry:
                        b = raw_entry if slot == 0 else None
                    elif isinstance(raw_entry, dict):
                        b = raw_entry.get(str(slot))
                    else:
                        b = None
                    me = PLAYERS.get(uid)
                    if not b or b.get("cash") is not None or not me:
                        self._reply(200, b'{"ok": false, "error": "nobet"}')
                        return
                    mx = m
                    win = int(b["amt"] * mx)
                    me["stars"] = int(me.get("stars", 0) or 0) + win
                    me["ts"] = time.time()
                    b["cash"] = mx
                    if mx >= 1.30:
                        _pass_add_xp(uid, b["amt"] * 0.2)
                    save_players()
                    if mx >= 2:
                        qprog(uid, "crashx2", 1)
                    stars = me["stars"]
                    if win >= FEED_MIN_WIN:
                        cap_x = f"×{cr_mult_of(idx):.2f}".replace(".", ",")
                        fed_crash = (uid, b.get("name") or "Игрок", int(b["amt"]), float(mx), int(win), cap_x)
                if fed_crash:
                    u_f, nm_f, amt_f, mx_f, win_f, cap_f = fed_crash
                    threading.Thread(
                        target=feed_win,
                        args=("🚀 **Краш**", u_f, nm_f, amt_f, mx_f, win_f),
                        kwargs={"img": "crash", "meta": {"auto": False, "crash_at": cap_f}},
                        daemon=True,
                    ).start()
                    push_live_win("stars", f"+{win_f} ⭐", "⭐", u_f)
                self._reply(200, json.dumps({"ok": True, "win": win, "mult": mx, "slot": slot,
                                             "stars": stars}).encode("utf-8"))'''


def backup_once(path: Path) -> None:
    bak = path.with_suffix(path.suffix + ".bak")
    if not bak.exists():
        shutil.copy2(path, bak)


def find_index_file(root: Path) -> Path | None:
    for name in ("index.html", "index.html.txt"):
        candidate = root / name
        if candidate.is_file():
            return candidate
    return None


def check_js_blocks(html_text: str) -> list[str]:
    node = shutil.which("node")
    if not node:
        return ["node не найден — проверка JS пропущена"]
    close_script = "<" + SLASH + "script>"
    scripts = re.findall(
        rf"<script\b[^>]*>([\s\S]*?){re.escape(close_script)}",
        html_text,
        flags=re.IGNORECASE,
    )
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, code in enumerate(scripts, start=1):
            if not code.strip():
                continue
            js_file = Path(tmp) / f"block_{i}.js"
            js_file.write_text(code, encoding="utf-8")
            proc = subprocess.run(
                [node, "--check", str(js_file)],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                first_line = (proc.stderr or "").strip().splitlines()[:1]
                errors.append(f"JS-ошибка в блоке #{i}: {' '.join(first_line)}")
    if not errors:
        return [f"синтаксис всех JS-блоков проверен ({len(scripts)} шт., OK)"]
    return errors


def fix_index(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    original = text
    notes: list[str] = []

    removed = 0
    for pkg in CONFLICT_CRASH_PKGS:
        pat = re.compile(
            rf'<(?:style|script)\b[^>]*id=["\'][^"\']*(?:m|pkg){pkg}[^"\']*["\'][^>]*>[\s\S]*?<{SLASH}(?:style|script)>\s*',
            flags=re.IGNORECASE,
        )
        text, n = pat.subn("", text)
        removed += n
    if removed:
        notes.append(f"удалены конфликтующие пакеты Краша 312–320 ({removed} шт.)")

    share_prefix = TME_BASE + SLASH + "share" + SLASH + "url?url="
    replacements = [
        (
            '"' + TME_BASE + '" + botName + "?start="',
            '"' + TME_BASE + SLASH + '" + botName + "?start="',
            "исправлен слэш в реф-ссылке (botName)",
        ),
        (
            '"' + TME_BASE + '" + encodeURIComponent(url) + "&text="',
            '"' + share_prefix + '" + encodeURIComponent(url) + "&text="',
            "исправлен URL шаринга (Пакет 262)",
        ),
        (
            '"' + TME_BASE + '" + encodeURIComponent(shareUrl) + "&text="',
            '"' + share_prefix + '" + encodeURIComponent(shareUrl) + "&text="',
            "исправлен URL шаринга (Пакет 265)",
        ),
    ]
    for old, new, label in replacements:
        count = text.count(old)
        if count:
            text = text.replace(old, new)
            notes.append(f"{label} ({count} шт.)")

    close_body = "<" + SLASH + "body>"
    if CLEAN_CRASH_MARKER not in text and close_body in text:
        text = OLD_GUARD_RE.sub("", text)
        text = text.replace(close_body, CLEAN_CRASH_BLOCK + close_body, 1)
        notes.append("установлен единый движок Краша m-clean-crash-v10 (2 слота, отмена, проверка честности)")

    opens = len(re.findall(r"<script\b", text, flags=re.IGNORECASE))
    closes = len(re.findall(r"<" + SLASH + r"script>", text, flags=re.IGNORECASE))
    if opens != closes:
        notes.append(f"ВНИМАНИЕ: не совпадает число открывающих ({opens}) и закрывающих ({closes}) тегов script")
        return notes

    if text != original:
        backup_once(path)
        path.write_text(text, encoding="utf-8")

    notes.extend(check_js_blocks(text))
    return notes


def fix_bot(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    original = text
    notes: list[str] = []

    old_hmac = "        if calc != given_hash:\n            return None"
    new_hmac = "        if not hmac.compare_digest(calc, given_hash):\n            return None"
    if old_hmac in text:
        text = text.replace(old_hmac, new_hmac, 1)
        notes.append("заменено сравнение хэша initData на hmac.compare_digest")

    if "CRASH_V10_SLOTS_AND_PROOF" not in text and "def cr_settle_auto(idx, ms):" in text:
        text = text.replace("def cr_settle_auto(idx, ms):", BOT_CRASH_HELPERS + "\ndef cr_settle_auto(idx, ms):", 1)
        notes.append("добавлены хелперы cr_proof_of и cr_iter_bets")

    text_new = text.replace("for uid, b in rd.items():", "for uid, _slot, b in cr_iter_bets(rd):")
    if text_new != text:
        text = text_new
        notes.append("обновлён обход ставок Краша под 2 слота")

    state_pat = re.compile(
        r'    my = None\n    my_stars = None\n    if user:[\s\S]*?    return \{"ok": True, "now": ms,[\s\S]*?"start": start, "schedule": sched\}',
    )
    state_repl = '''    my_slots = [None, None]
    my = None
    my_stars = None
    if user:
        uid = str(user.get("id", ""))
        raw_user_bet = rd.get(uid)
        if isinstance(raw_user_bet, dict) and "amt" in raw_user_bet:
            my_slots[0] = {
                "amt": raw_user_bet["amt"],
                "auto": raw_user_bet.get("auto"),
                "cash": bool(raw_user_bet.get("cash")),
                "mult": float(raw_user_bet["cash"]) if raw_user_bet.get("cash") else (m if ph == "fly" else 0.0),
            }
        elif isinstance(raw_user_bet, dict):
            for s_idx in (0, 1):
                sb = raw_user_bet.get(str(s_idx))
                if isinstance(sb, dict):
                    my_slots[s_idx] = {
                        "amt": sb["amt"],
                        "auto": sb.get("auto"),
                        "cash": bool(sb.get("cash")),
                        "mult": float(sb["cash"]) if sb.get("cash") else (m if ph == "fly" else 0.0),
                    }
        my = my_slots[0] or my_slots[1]
        p = PLAYERS.get(uid)
        if p:
            my_stars = int(p.get("stars", 0) or 0)
    hist_idxs = [idx - 1 - k for k in range(20) if idx - 1 - k >= 0]
    hist = [cr_mult_of(hi) for hi in hist_idxs]
    proofs = [cr_proof_of(hi) for hi in hist_idxs]
    last_idx = idx - 1
    last_m = cr_mult_of(last_idx) if last_idx >= 0 else 1.01
    return {"ok": True, "now": ms, "idx": idx,
            "lastIdx": last_idx,
            "lastMult": last_m,
            "phase": phase, "t": t, "left": left,
            "mult": m, "rate": rate,
            "nextMs": left, "bets": bets, "me": my, "mySlots": my_slots, "wallet": my_stars,
            "hist": hist, "proofs": proofs, "online": online,
            "start": start, "schedule": sched}'''
    if '"proofs": proofs' not in text:
        text, count = state_pat.subn(state_repl, text, count=1)
        if count:
            notes.append("обновлён ответ cr_state_response (mySlots + proofs)")

    endpoints_pat = re.compile(
        r'            elif self\.path\.startswith\("/api/crash/bet"\):[\s\S]*?(?=            elif self\.path\.startswith\("/api/ach/claim"\):)',
    )
    if '"/api/crash/cancel"' not in text:
        text, count = endpoints_pat.subn(BOT_CRASH_ENDPOINTS + "\n\n", text, count=1)
        if count:
            notes.append("добавлен /api/crash/cancel и поддержка слотов 0/1 в bet/cashout")

    if text != original:
        backup_once(path)
        path.write_text(text, encoding="utf-8")

    try:
        py_compile.compile(str(path), doraise=True)
        notes.append("синтаксис bot.py проверен (py_compile OK)")
    except py_compile.PyCompileError as exc:
        notes.append(f"ОШИБКА СИНТАКСИСА в bot.py: {exc}")

    return notes


def fix_amvera(path: Path) -> list[str]:
    if not path.is_file():
        path.write_text(AMVERA_SINGLETON, encoding="utf-8")
        return ["создан amvera.yml с singleton: true"]
    current = path.read_text(encoding="utf-8")
    if "singleton: true" not in current:
        backup_once(path)
        path.write_text(AMVERA_SINGLETON, encoding="utf-8")
        return ["обновлён amvera.yml до конфигурации singleton: true"]
    return ["amvera.yml уже использует singleton: true"]


def main() -> None:
    root = Path(__file__).resolve().parent

    idx = find_index_file(root)
    if idx:
        print(f"[{idx.name}]")
        for note in fix_index(idx) or ["правок не потребовалось"]:
            print(" -", note)
    else:
        print("[index.html] файл не найден рядом со скриптом")

    bot_py = root / "bot.py"
    if bot_py.is_file():
        print("[bot.py]")
        for note in fix_bot(bot_py):
            print(" -", note)
    else:
        print("[bot.py] файл не найден рядом со скриптом")

    print("[amvera.yml]")
    for note in fix_amvera(root / "amvera.yml"):
        print(" -", note)


if __name__ == "__main__":
    main()
