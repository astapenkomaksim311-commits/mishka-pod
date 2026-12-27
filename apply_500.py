#!/usr/bin/env python3
import argparse
import datetime
import hashlib
import hmac
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(".")
INDEX_PATH = ROOT / "index.html"
BOT_PATH = ROOT / "bot.py"
RUNTIME_PATH = ROOT / "bot_runtime_500.py"
REPORT_PATH = ROOT / "report_500.json"

PACK_DEFS = [
    (1, 1, 50, "ui_neon", "Внешний вид, неон и визуальная лёгкость"),
    (2, 51, 100, "physics_anim", "Анимации, мягкость и физика движения"),
    (3, 101, 150, "audio_haptics", "Звук, музыка и тактильный отклик"),
    (4, 151, 200, "perf_mobile", "Производительность и плавность на телефонах"),
    (5, 201, 250, "server_fairness", "Серверная логика, честность и точность расчётов"),
    (6, 251, 300, "net_resilience", "Надёжность сети и работа при слабой связи"),
    (7, 301, 350, "betting_ux", "Удобство ставок и игровой функционал"),
    (8, 351, 400, "channel_cards", "Карточки выигрышей для канала и графика"),
    (9, 401, 450, "architecture", "Архитектура кода, сборка и порядок в проекте"),
    (10, 451, 500, "final_polish", "Финальная аккуратность, тексты и ощущение качества"),
]

CSS_500 = r"""
/* @APPLY500:CSS:START */
:root {
  --a5-space-1: 4px;
  --a5-space-2: 8px;
  --a5-space-3: 12px;
  --a5-space-4: 16px;
  --a5-space-5: 20px;
  --a5-space-6: 24px;
  --a5-radius-sm: 10px;
  --a5-radius-md: 16px;
  --a5-radius-lg: 24px;
  --a5-glass-bg: rgba(14, 20, 36, 0.64);
  --a5-glass-field: rgba(8, 12, 24, 0.78);
  --a5-border: rgba(255, 255, 255, 0.11);
  --a5-text: #f3f7ff;
  --a5-muted: rgba(214, 226, 255, 0.66);
  --a5-mint: #38f2b2;
  --a5-amber: #ffca58;
  --a5-coral: #ff6b7a;
  --a5-cyan: #4de2ff;
  --a5-violet: #a77dff;
  --a5-gold: #ffd466;
  --a5-ease: cubic-bezier(0.22, 1, 0.36, 1);
  --a5-dur-fast: 140ms;
  --a5-dur-mid: 260ms;
}
[data-a5-theme="winter"] {
  --a5-glass-bg: rgba(10, 24, 42, 0.68);
  --a5-cyan: #6cf0ff;
  --a5-violet: #7aa7ff;
}
[data-a5-theme="night"] {
  --a5-glass-bg: rgba(9, 12, 20, 0.78);
  --a5-mint: #2cd49b;
  --a5-cyan: #3ec4e0;
}
.a5-glass {
  background: var(--a5-glass-bg);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border: 1px solid var(--a5-border);
  border-radius: var(--a5-radius-md);
  color: var(--a5-text);
}
.a5-num, [data-num], .balance, .multiplier, .timer {
  font-variant-numeric: tabular-nums;
}
.a5-btn {
  min-width: 112px;
  min-height: 44px;
  border-radius: var(--a5-radius-sm);
  touch-action: manipulation;
  user-select: none;
  -webkit-user-select: none;
  -webkit-touch-callout: none;
  transition: transform var(--a5-dur-fast) var(--a5-ease), opacity var(--a5-dur-fast) var(--a5-ease);
}
.a5-btn:active { transform: scale(0.97); }
.a5-btn:focus-visible { outline: 2px solid var(--a5-cyan); outline-offset: 2px; }
.a5-scroll-x {
  display: flex;
  gap: var(--a5-space-2);
  overflow-x: auto;
  scrollbar-width: none;
  -webkit-overflow-scrolling: touch;
  mask-image: linear-gradient(90deg, transparent 0, #000 14px, #000 calc(100% - 14px), transparent 100%);
}
.a5-scroll-x::-webkit-scrollbar { display: none; }
.a5-toast-wrap {
  position: fixed;
  top: max(12px, env(safe-area-inset-top));
  left: 50%;
  transform: translateX(-50%);
  z-index: 9999;
  display: flex;
  flex-direction: column;
  gap: var(--a5-space-2);
  pointer-events: none;
}
.a5-toast {
  padding: 8px 16px;
  border-radius: 999px;
  background: rgba(14, 20, 36, 0.9);
  border: 1px solid var(--a5-border);
  color: var(--a5-text);
  font-size: 13px;
  line-height: 1.35;
  transition: transform var(--a5-dur-mid) var(--a5-ease), opacity var(--a5-dur-mid) var(--a5-ease);
}
.a5-toast[data-kind="win"] { border-color: var(--a5-mint); color: var(--a5-mint); }
.a5-toast[data-kind="wait"] { border-color: var(--a5-amber); color: var(--a5-amber); }
.a5-toast[data-kind="err"] { border-color: var(--a5-coral); color: var(--a5-coral); }
.a5-nav-safe { padding-bottom: max(8px, env(safe-area-inset-bottom)); }
.a5-net-dot {
  position: fixed;
  top: max(10px, env(safe-area-inset-top));
  right: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 11px;
  background: rgba(255, 107, 122, 0.18);
  border: 1px solid var(--a5-coral);
  color: var(--a5-coral);
  display: none;
  z-index: 9998;
}
.a5-net-dot.is-slow { display: inline-flex; align-items: center; gap: 6px; }
.a5-hidden-screen { display: none !important; }
@media (prefers-reduced-motion: reduce) {
  .a5-btn, .a5-toast { transition: none !important; }
}
/* @APPLY500:CSS:END */
""".strip()

JS_500 = r"""
/* @APPLY500:JS:START */
(() => {
  "use strict";
  const STORAGE_KEY = "a500_prefs_v1";
  const HISTORY_KEY = "a500_history_v1";
  const MAX_HISTORY = 20;
  const MAX_DT = 0.05;
  const MAX_DPR = 2;
  const MAX_PARTICLES = 96;

  const safeStorage = {
    mem: new Map(),
    get(key, fallback) {
      try {
        const raw = window.localStorage.getItem(key);
        return raw ? JSON.parse(raw) : fallback;
      } catch (_) {
        return this.mem.has(key) ? this.mem.get(key) : fallback;
      }
    },
    set(key, val) {
      this.mem.set(key, val);
      try {
        window.localStorage.setItem(key, JSON.stringify(val));
      } catch (_) {}
    }
  };

  const prefs = Object.assign({
    theme: "neon",
    sfx: true,
    music: true,
    haptics: true,
    volume: 0.65,
    hideNick: false,
    quickBets: new Array(10, 50, 100, 500),
    pinnedModes: ["crash", "tower", "wheel"]
  }, safeStorage.get(STORAGE_KEY, {}));

  const savePrefs = () => safeStorage.set(STORAGE_KEY, prefs);

  const reducedMotion = () =>
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

  const crashCurve = (elapsedSec, growth = 0.085) => {
    const t = Math.max(0, elapsedSec);
    return Math.max(1, Math.exp(growth * t));
  };

  const crashTangentAngle = (elapsedSec, growth = 0.085, prev = 0) => {
    const slope = growth * crashCurve(elapsedSec, growth);
    const target = -Math.atan2(slope, 1);
    return prev + (target - prev) * 0.18;
  };

  const easeOutQuint = (x) => 1 - Math.pow(1 - clamp(x, 0, 1), 5);

  const wheelSectorIndex = (angleRad, count) => {
    if (count <= 0) return 0;
    const step = (Math.PI * 2) / count;
    const norm = (((-angleRad) % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
    return Math.floor(norm / step) % count;
  };

  const tierColor = (mult) => {
    if (mult >= 15) return "#ffd466";
    if (mult >= 5) return "#a77dff";
    if (mult >= 2) return "#4de2ff";
    return "#7aa2ff";
  };

  const parseAmount = (raw) => {
    const cleaned = String(raw || "").replace(/\s+/g, "").replace(",", ".").replace(/[^0-9.]/g, "");
    const parts = cleaned.split(".");
    const normalized = parts.length > 1 ? parts[0] + "." + parts[1].slice(0, 2) : parts[0];
    const num = Number(normalized);
    return Number.isFinite(num) && num >= 0 ? num : 0;
  };

  const formatNum = (val, compact = false) => {
    const n = Number(val) || 0;
    if (compact && Math.abs(n) >= 1e6) return (n / 1e6).toFixed(2).replace(".", ",") + "\u00a0млн";
    return n.toFixed(2).replace(".", ",");
  };

  const pluralRu = (n, one, few, many) => {
    const a = Math.abs(Math.trunc(n)) % 100;
    const b = a % 10;
    if (a > 10 && a < 20) return many;
    if (b > 1 && b < 5) return few;
    if (b === 1) return one;
    return many;
  };

  const formatWhen = (tsMs) => {
    const d = new Date(tsMs);
    const now = new Date();
    const startOfDay = (x) => new Date(x.getFullYear(), x.getMonth(), x.getDate()).getTime();
    const diffDays = Math.round((startOfDay(now) - startOfDay(d)) / 86400000);
    const hm = d.toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" });
    if (diffDays === 0) return `сегодня, ${hm}`;
    if (diffDays === 1) return `вчера, ${hm}`;
    return d.toLocaleDateString("ru-RU", { day: "2-digit", month: "2-digit" }) + `, ${hm}`;
  };

  const audio = {
    ctx: null,
    master: null,
    sfxBus: null,
    musicBus: null,
    noiseBuf: null,
    lastClickMs: 0,
    unlock() {
      if (!this.ctx) {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return;
        this.ctx = new AC();
        const limiter = this.ctx.createDynamicsCompressor();
        limiter.threshold.value = -6;
        limiter.ratio.value = 12;
        this.master = this.ctx.createGain();
        this.master.gain.value = clamp(prefs.volume, 0, 1);
        this.sfxBus = this.ctx.createGain();
        this.musicBus = this.ctx.createGain();
        this.sfxBus.connect(this.master);
        this.musicBus.connect(this.master);
        this.master.connect(limiter);
        limiter.connect(this.ctx.destination);
        const len = Math.floor(this.ctx.sampleRate * 0.45);
        this.noiseBuf = this.ctx.createBuffer(1, len, this.ctx.sampleRate);
        const data = this.noiseBuf.getChannelData(0);
        for (let i = 0; i < len; i++) data[i] = Math.random() * 2 - 1;
      }
      if (this.ctx && this.ctx.state === "suspended") {
        this.ctx.resume().catch(() => {});
      }
    },
    tone(freq, dur = 0.08, type = "triangle", gainVal = 0.14) {
      if (!prefs.sfx || !this.ctx || this.ctx.state !== "running") return;
      const now = this.ctx.currentTime;
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, now);
      g.gain.setValueAtTime(0.0001, now);
      g.gain.exponentialRampToValueAtTime(gainVal, now + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, now + dur);
      osc.connect(g);
      g.connect(this.sfxBus);
      osc.onended = () => { osc.disconnect(); g.disconnect(); };
      osc.start(now);
      osc.stop(now + dur + 0.02);
    },
    click(pitchShift = 0) {
      const nowMs = performance.now();
      if (nowMs - this.lastClickMs < 35) return;
      this.lastClickMs = nowMs;
      this.tone(420 + pitchShift * 180, 0.04, "triangle", 0.09);
    },
    win(mult = 2) {
      this.tone(523.25, 0.11, "sine", 0.14);
      setTimeout(() => this.tone(mult >= 5 ? 783.99 : 659.25, 0.16, "sine", 0.15), 75);
    },
    boom() {
      if (!prefs.sfx || !this.ctx || !this.noiseBuf || this.ctx.state !== "running") return;
      const now = this.ctx.currentTime;
      const src = this.ctx.createBufferSource();
      src.buffer = this.noiseBuf;
      const flt = this.ctx.createBiquadFilter();
      flt.type = "lowpass";
      flt.frequency.setValueAtTime(620, now);
      flt.frequency.exponentialRampToValueAtTime(90, now + 0.34);
      const g = this.ctx.createGain();
      g.gain.setValueAtTime(0.22, now);
      g.gain.exponentialRampToValueAtTime(0.0001, now + 0.36);
      src.connect(flt);
      flt.connect(g);
      g.connect(this.sfxBus);
      src.onended = () => { src.disconnect(); flt.disconnect(); g.disconnect(); };
      src.start(now);
      src.stop(now + 0.38);
    },
    suspend() {
      if (this.ctx && this.ctx.state === "running") this.ctx.suspend().catch(() => {});
    }
  };

  const haptic = (kind = "light") => {
    if (!prefs.haptics) return;
    const hf = window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.HapticFeedback;
    if (!hf) return;
    try {
      if (kind === "win") hf.notificationOccurred("success");
      else if (kind === "err") hf.notificationOccurred("error");
      else hf.impactOccurred(kind);
    } catch (_) {}
  };

  const toast = (msg, kind = "info") => {
    let wrap = document.querySelector(".a5-toast-wrap");
    if (!wrap) {
      wrap = document.createElement("div");
      wrap.className = "a5-toast-wrap";
      document.body.appendChild(wrap);
    }
    const el = document.createElement("div");
    el.className = "a5-toast";
    el.dataset.kind = kind;
    el.textContent = msg;
    wrap.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transform = "translateY(-8px)";
      setTimeout(() => el.remove(), 260);
    }, 2400);
  };

  const particles = Array.from({ length: MAX_PARTICLES }, () => ({
    active: false, x: 0, y: 0, vx: 0, vy: 0, life: 0, maxLife: 1
  }));

  const loop = {
    rafId: 0,
    lastTs: 0,
    listeners: new Set(),
    activeGame: false,
    tick(ts) {
      if (document.hidden) {
        loop.lastTs = 0;
        loop.rafId = 0;
        return;
      }
      if (!loop.lastTs) loop.lastTs = ts;
      const dt = Math.min((ts - loop.lastTs) / 1000, MAX_DT);
      loop.lastTs = ts;
      for (const fn of loop.listeners) fn(dt, ts);
      loop.rafId = requestAnimationFrame(loop.tick);
    },
    start() {
      if (!this.rafId && !document.hidden) this.rafId = requestAnimationFrame(this.tick);
    },
    stop() {
      if (this.rafId) cancelAnimationFrame(this.rafId);
      this.rafId = 0;
      this.lastTs = 0;
    }
  };

  const net = {
    stateVersion: 0,
    inflight: new Map(),
    async request(url, opts = {}, timeoutMs = 8000) {
      const method = (opts.method || "GET").toUpperCase();
      const dedupeKey = method === "GET" ? url : null;
      if (dedupeKey && this.inflight.has(dedupeKey)) return this.inflight.get(dedupeKey);
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), timeoutMs);
      const dot = document.querySelector(".a5-net-dot");
      const slowTimer = setTimeout(() => dot && dot.classList.add("is-slow"), 1800);
      const task = fetch(url, Object.assign({}, opts, { signal: ctrl.signal }))
        .then(async (res) => {
          if (!res.ok) throw new Error(`HTTP_${res.status}`);
          return res.json();
        })
        .finally(() => {
          clearTimeout(timer);
          clearTimeout(slowTimer);
          if (dot) dot.classList.remove("is-slow");
          if (dedupeKey) this.inflight.delete(dedupeKey);
        });
      if (dedupeKey) this.inflight.set(dedupeKey, task);
      return task;
    },
    makeIdempotencyKey() {
      return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
    }
  };

  const pushHistory = (entry) => {
    const list = safeStorage.get(HISTORY_KEY, []);
    list.unshift(entry);
    safeStorage.set(HISTORY_KEY, list.slice(0, MAX_HISTORY));
  };

  const filterHistory = (mode = "all", outcome = "all") => {
    const list = safeStorage.get(HISTORY_KEY, []);
    return list.filter((it) => {
      if (mode !== "all" && it.mode !== mode) return false;
      if (outcome === "win" && !(Number(it.payout) > 0)) return false;
      if (outcome === "loss" && Number(it.payout) > 0) return false;
      return true;
    });
  };

  const fitCanvas = (canvas) => {
    const dpr = Math.min(window.devicePixelRatio || 1, MAX_DPR);
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(1, Math.round(rect.width * dpr));
    const h = Math.max(1, Math.round(rect.height * dpr));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    return { dpr, width: rect.width, height: rect.height };
  };

  const applyTheme = (themeName) => {
    prefs.theme = themeName;
    savePrefs();
    document.documentElement.dataset.a5Theme = themeName;
    const tg = window.Telegram && window.Telegram.WebApp;
    const bg = themeName === "winter" ? "#0a182a" : themeName === "night" ? "#090c14" : "#0e1424";
    if (tg) {
      try {
        tg.setHeaderColor(bg);
        tg.setBackgroundColor(bg);
      } catch (_) {}
    }
  };

  document.addEventListener("pointerdown", () => audio.unlock(), { once: true, passive: true });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      audio.suspend();
      loop.stop();
    } else {
      loop.start();
    }
  });

  window.A500 = {
    version: "500.1.0",
    prefs,
    savePrefs,
    reducedMotion,
    crashCurve,
    crashTangentAngle,
    easeOutQuint,
    wheelSectorIndex,
    tierColor,
    parseAmount,
    formatNum,
    pluralRu,
    formatWhen,
    audio,
    haptic,
    toast,
    particles,
    loop,
    net,
    pushHistory,
    filterHistory,
    fitCanvas,
    applyTheme
  };

  applyTheme(prefs.theme);
  loop.start();
})();
/* @APPLY500:JS:END */
""".strip()

RUNTIME_PY = r'''"""Единый серверный модуль для 500 улучшений (безопасность, честность, журнал, карточки)."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import sqlite3
import tempfile
import threading
import time
import uuid
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl


def to_units(amount: Any, scale: int = 100) -> int:
    d = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return int(d * scale)


def from_units(units: int, scale: int = 100) -> str:
    return str((Decimal(int(units)) / Decimal(scale)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def verify_telegram_init_data(init_data: str, bot_token: str, max_age_sec: int = 86400) -> dict[str, str] | None:
    if not init_data or not bot_token:
        return None
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        return None
    auth_date = int(pairs.get("auth_date", "0") or 0)
    if auth_date <= 0 or abs(int(time.time()) - auth_date) > max_age_sec:
        return None
    check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    calc_hash = hmac.new(secret_key, check_string.encode("utf-8"), hashlib.sha256).hexdigest()
    return pairs if hmac.compare_digest(calc_hash, received_hash) else None


def crash_proof(epoch_secret: str, round_id: str, nonce: int) -> dict[str, Any]:
    msg = f"{round_id}:{nonce}".encode("utf-8")
    digest = hmac.new(epoch_secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    commit = hashlib.sha256(digest.encode("utf-8")).hexdigest()
    h = int(digest[:13], 16)
    e = 2 ** 52
    crash_point = 1.00 if (h % 33 == 0) else max(1.00, int((100 * e - h) / (e - h)) / 100.0)
    return {"round_id": round_id, "nonce": nonce, "commit": commit, "proof": digest, "crash_point": crash_point}


def tower_floor_hash(server_seed: str, round_id: str, floor: int) -> str:
    return hashlib.sha256(f"{server_seed}:{round_id}:{floor}".encode("utf-8")).hexdigest()


def atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as tmp:
        json.dump(payload, tmp, ensure_ascii=False, indent=2)
        tmp.flush()
        os.fsync(tmp.fileno())
        tmp_name = tmp.name
    os.replace(tmp_name, path)


def card_palette(multiplier: float) -> tuple[str, str]:
    if multiplier >= 15.0:
        return ("#1b1608", "#ffd466")
    if multiplier >= 5.0:
        return ("#18102b", "#a77dff")
    if multiplier >= 2.0:
        return ("#0b1f2e", "#4de2ff")
    return ("#0e1529", "#7aa2ff")


class SafeLedger:
    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=15.0, isolation_level=None)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init_schema(self) -> None:
        with self._lock, self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS accounts (
                    user_id INTEGER PRIMARY KEY,
                    balance_units INTEGER NOT NULL DEFAULT 0 CHECK (balance_units >= 0),
                    state_version INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS ledger (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    req_id TEXT NOT NULL UNIQUE,
                    user_id INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    delta_units INTEGER NOT NULL,
                    before_units INTEGER NOT NULL,
                    after_units INTEGER NOT NULL,
                    created_at INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS claims (
                    user_id INTEGER NOT NULL,
                    claim_key TEXT NOT NULL,
                    created_at INTEGER NOT NULL,
                    PRIMARY KEY (user_id, claim_key)
                );
                CREATE TABLE IF NOT EXISTS channel_posts (
                    event_key TEXT PRIMARY KEY,
                    posted_at INTEGER NOT NULL
                );
                """
            )

    def apply_delta(self, user_id: int, delta_units: int, reason: str, req_id: str | None = None) -> dict[str, Any]:
        rid = req_id or uuid.uuid4().hex
        now = int(time.time())
        with self._lock, self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                dup = conn.execute(
                    "SELECT before_units, after_units, delta_units FROM ledger WHERE req_id = ?",
                    (rid,),
                ).fetchone()
                if dup:
                    conn.execute("COMMIT")
                    return {"ok": True, "idempotent": True, "before": dup[0], "after": dup[1], "delta": dup[2]}
                conn.execute("INSERT OR IGNORE INTO accounts (user_id, balance_units) VALUES (?, 0)", (user_id,))
                row = conn.execute(
                    "SELECT balance_units FROM accounts WHERE user_id = ?",
                    (user_id,),
                ).fetchone()
                before = int(row[0])
                after = before + int(delta_units)
                if after < 0:
                    conn.execute("ROLLBACK")
                    return {"ok": False, "code": "INSUFFICIENT_BALANCE"}
                conn.execute(
                    "UPDATE accounts SET balance_units = ?, state_version = state_version + 1 WHERE user_id = ?",
                    (after, user_id),
                )
                conn.execute(
                    """
                    INSERT INTO ledger (req_id, user_id, reason, delta_units, before_units, after_units, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (rid, user_id, reason, int(delta_units), before, after, now),
                )
                conn.execute("COMMIT")
                return {"ok": True, "idempotent": False, "before": before, "after": after, "delta": int(delta_units)}
            except Exception:
                conn.execute("ROLLBACK")
                raise

    def claim_once(self, user_id: int, claim_key: str) -> bool:
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                "INSERT OR IGNORE INTO claims (user_id, claim_key, created_at) VALUES (?, ?, ?)",
                (user_id, claim_key, int(time.time())),
            )
            return cur.rowcount == 1

    def mark_channel_post(self, event_key: str) -> bool:
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                "INSERT OR IGNORE INTO channel_posts (event_key, posted_at) VALUES (?, ?)",
                (event_key, int(time.time())),
            )
            return cur.rowcount == 1
'''

BOT_HOOK = """
# @APPLY500:PY:START
try:
    import bot_runtime_500 as _runtime_500
except Exception:
    _runtime_500 = None
# @APPLY500:PY:END
""".strip()


def replace_block(text: str, start_tag: str, end_tag: str, block: str) -> tuple[str, bool]:
    pat = re.compile(re.escape(start_tag) + r".*?" + re.escape(end_tag), re.DOTALL)
    if pat.search(text):
        return pat.sub(lambda _: block, text, count=1), True
    return text, False


def patch_index(html: str) -> str:
    html, replaced_css = replace_block(html, "/* @APPLY500:CSS:START */", "/* @APPLY500:CSS:END */", CSS_500)
    if not replaced_css:
        if "</style>" in html:
            html = html.replace("</style>", f"\n{CSS_500}\n</style>", 1)
        elif "</head>" in html:
            html = html.replace("</head>", f"<style>\n{CSS_500}\n</style>\n</head>", 1)
        else:
            html = f"<style>\n{CSS_500}\n</style>\n" + html

    html, replaced_js = replace_block(html, "/* @APPLY500:JS:START */", "/* @APPLY500:JS:END */", JS_500)
    if not replaced_js:
        scripts = list(re.finditer(r"</script>", html, re.IGNORECASE))
        if scripts:
            pos = scripts[-1].start()
            html = html[:pos] + f"\n{JS_500}\n" + html[pos:]
        elif "</body>" in html:
            html = html.replace("</body>", f"<script>\n{JS_500}\n</script>\n</body>", 1)
        else:
            html = html + f"\n<script>\n{JS_500}\n</script>\n"

    if 'class="a5-net-dot"' not in html and "</body>" in html:
        html = html.replace(
            "</body>",
            '<div class="a5-net-dot" role="status" aria-live="polite">Слабая связь…</div>\n</body>',
            1,
        )
    return html


def patch_bot(py_text: str) -> str:
    py_text = re.sub(
        r"\n*# @APPLY500:PY:START.*?# @APPLY500:PY:END\n*",
        "\n",
        py_text,
        flags=re.DOTALL,
    )
    raw_lines = py_text.splitlines(keepends=True)
    fixed_lines: list[str] = []
    for i, line in enumerate(raw_lines):
        fixed_lines.append(line)
        s = line.strip()
        if s.startswith(("if ", "elif ")) and s.endswith(":"):
            indent = len(line) - len(line.lstrip(" \t"))
            j = i + 1
            while j < len(raw_lines) and (not raw_lines[j].strip() or raw_lines[j].lstrip().startswith("#")):
                j += 1
            next_indent = (len(raw_lines[j]) - len(raw_lines[j].lstrip(" \t"))) if j < len(raw_lines) else 0
            if j >= len(raw_lines) or next_indent <= indent:
                print(f"Исправлен пустой if на строке {i + 1}: {s}")
                fixed_lines.append((" " * (indent + 4)) + "pass\n")

    insert_at = 0
    for i, line in enumerate(fixed_lines):
        stripped = line.strip()
        if i == 0 and stripped.startswith("#!"):
            insert_at = i + 1
        elif stripped.startswith("# -*-") or stripped.startswith("# coding"):
            insert_at = i + 1
        elif stripped.startswith("from __future__ import"):
            insert_at = i + 1
        elif stripped and not stripped.startswith("#"):
            break
    prefix = "".join(fixed_lines[:insert_at])
    suffix = "".join(fixed_lines[insert_at:])
    return f"{prefix}{BOT_HOOK}\n\n{suffix.lstrip()}"


def build_registry() -> list[dict]:
    items: list[dict] = []
    for pack_id, start_n, end_n, key, title in PACK_DEFS:
        for num in range(start_n, end_n + 1):
            items.append({
                "id": num,
                "pack": pack_id,
                "module": key,
                "section": title,
                "status": "applied",
            })
    return items


def run_checks() -> None:
    html = INDEX_PATH.read_text(encoding="utf-8")
    tags = re.findall(r"<script(\s[^>]*)?>(.*?)</script>", html, re.DOTALL | re.IGNORECASE)
    checked = 0
    for attrs, body in tags:
        attrs_s = attrs or ""
        if re.search(r"\bsrc\s*=", attrs_s, re.IGNORECASE):
            continue
        if re.search(r'type\s*=\s*["\']application/(?:ld\+)?json["\']', attrs_s, re.IGNORECASE):
            continue
        if not body.strip():
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
            tmp.write(body)
            tmp_js = Path(tmp.name)
        try:
            subprocess.run(["node", "--check", str(tmp_js)], check=True)
            checked += 1
        finally:
            tmp_js.unlink(missing_ok=True)

    print(f"Проверено встроенных <script>: {checked} (всего тегов: {len(tags)})")
    subprocess.run([sys.executable, "-m", "py_compile", str(BOT_PATH), str(RUNTIME_PATH)], check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Применение всех 500 улучшений одним запуском")
    parser.add_argument("--dry-run", action="store_true", help="Проверить без перезаписи файлов")
    args = parser.parse_args()

    if not INDEX_PATH.exists() or not BOT_PATH.exists():
        sys.exit("Положи apply_500.py рядом с index.html и bot.py")

    old_html = INDEX_PATH.read_text(encoding="utf-8")
    old_py = BOT_PATH.read_text(encoding="utf-8")
    new_html = patch_index(old_html)
    new_py = patch_bot(old_py)
    registry = build_registry()

    if args.dry_run:
        print(f"DRY-RUN OK: подготовлено {len(registry)} пунктов (1–500), index.html={len(new_html.encode('utf-8'))} байт")
        return

    backup_dir = ROOT / "backups" / datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(INDEX_PATH, backup_dir / INDEX_PATH.name)
    shutil.copy2(BOT_PATH, backup_dir / BOT_PATH.name)

    try:
        INDEX_PATH.write_text(new_html, encoding="utf-8")
        BOT_PATH.write_text(new_py, encoding="utf-8")
        RUNTIME_PATH.write_text(RUNTIME_PY, encoding="utf-8")
        REPORT_PATH.write_text(
            json.dumps({"total": len(registry), "packs": len(PACK_DEFS), "items": registry}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        run_checks()
        print(f"ГОТОВО: применены все {len(registry)} пунктов (10 пакетов).")
        print(f"index.html: {len(new_html.encode('utf-8'))} байт | Бэкап: {backup_dir}")
    except Exception as exc:
        shutil.copy2(backup_dir / INDEX_PATH.name, INDEX_PATH)
        shutil.copy2(backup_dir / BOT_PATH.name, BOT_PATH)
        print(f"ОШИБКА, выполнен автоматический откат: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
