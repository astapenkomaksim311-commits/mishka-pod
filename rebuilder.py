import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

CONFIG = {
    "app_title": "Mishka Game",
    "bot_username": "MishkaRunGame_bot",
    "accent_primary": "#38bdf8",
    "accent_secondary": "#34d399",
    "accent_warm": "#fbbf24",
    "bg_deep": "#070c18",
    "bg_surface": "#0f172a",
    "bg_elevated": "#16223b",
    "radius_card": "20px",
    "radius_btn": "14px",
    "note": "Чистая пересборка: ровная сетка, моментальные нажатия, 2 слота Краша",
}

AMVERA_YAML = """meta:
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

REQUIREMENTS_TXT = "pyTelegramBotAPI\nPillow\n"


def build_clean_html(cfg: dict) -> str:
    title = cfg["app_title"]
    bot_user = cfg["bot_username"].lstrip("@")
    p = cfg["accent_primary"]
    s = cfg["accent_secondary"]
    w = cfg["accent_warm"]
    bg = cfg["bg_deep"]
    surf = cfg["bg_surface"]
    elev = cfg["bg_elevated"]
    rc = cfg["radius_card"]
    rb = cfg["radius_btn"]

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<title>{title}</title>
<script src="https://telegram.org"></script>
<style>
:root {{
  --bg: {bg};
  --surf: {surf};
  --elev: {elev};
  --line: rgba(148, 163, 184, 0.18);
  --text: #f8fafc;
  --muted: #94a3b8;
  --p: {p};
  --s: {s};
  --w: {w};
  --bad: #fb7185;
  --rc: {rc};
  --rb: {rb};
}}
*, *::before, *::after {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
  -webkit-tap-highlight-color: transparent;
}}
html, body {{
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  user-select: none;
  -webkit-user-select: none;
  touch-action: manipulation;
}}
input {{
  user-select: text;
  -webkit-user-select: text;
  font-family: inherit;
}}
button {{
  font-family: inherit;
  color: inherit;
  border: none;
  cursor: pointer;
  touch-action: manipulation;
  transition: transform 0.08s ease, opacity 0.12s ease;
}}
button:active {{
  transform: scale(0.96);
}}
button:disabled {{
  opacity: 0.48;
  cursor: default;
  transform: none;
}}
#app {{
  display: flex;
  flex-direction: column;
  width: 100%;
  height: 100%;
  background:
    radial-gradient(ellipse at 18% 0%, rgba(56, 189, 248, 0.16), transparent 46%),
    radial-gradient(ellipse at 85% 4%, rgba(52, 211, 153, 0.14), transparent 44%),
    var(--bg);
}}
#topbar {{
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: calc(10px + env(safe-area-inset-top)) 14px 10px;
  background: rgba(7, 12, 24, 0.94);
  border-bottom: 1px solid var(--line);
}}
.brand {{
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
  font-weight: 900;
  font-size: 15px;
}}
.brand-dot {{
  width: 32px;
  height: 32px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: linear-gradient(135deg, #0f766e, #1d4ed8);
  font-size: 16px;
  flex-shrink: 0;
}}
.bal-box {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 34px;
  padding: 0 4px 0 12px;
  border-radius: 99px;
  background: var(--surf);
  border: 1px solid var(--line);
  font-size: 13px;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
}}
.pill-cta {{
  height: 26px;
  padding: 0 11px;
  border-radius: 99px;
  background: linear-gradient(125deg, var(--s), var(--p));
  color: #04121d;
  font-size: 11.5px;
  font-weight: 900;
}}
#viewport {{
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  -webkit-overflow-scrolling: touch;
  padding: 12px 14px calc(84px + env(safe-area-inset-bottom));
}}
.container {{
  width: 100%;
  max-width: 440px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}}
.card {{
  background: var(--surf);
  border: 1px solid var(--line);
  border-radius: var(--rc);
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  overflow: hidden;
}}
.grid-2 {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 9px;
}}
.grid-3 {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}}
.mode-tile {{
  min-height: 86px;
  padding: 13px;
  border-radius: var(--rc);
  background: var(--elev);
  border: 1px solid var(--line);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  align-items: flex-start;
  text-align: left;
  gap: 4px;
  overflow: hidden;
}}
.mode-tile b {{
  font-size: 15px;
  font-weight: 900;
}}
.mode-tile span {{
  font-size: 11px;
  color: var(--muted);
  line-height: 1.25;
}}
.btn-primary {{
  width: 100%;
  min-height: 44px;
  padding: 0 14px;
  border-radius: var(--rb);
  background: linear-gradient(125deg, var(--s), var(--p));
  color: #04121d;
  font-size: 14px;
  font-weight: 900;
}}
.btn-soft {{
  width: 100%;
  min-height: 40px;
  padding: 0 12px;
  border-radius: var(--rb);
  background: var(--elev);
  border: 1px solid var(--line);
  color: var(--text);
  font-size: 13px;
  font-weight: 800;
}}
.btn-danger {{
  width: 100%;
  min-height: 40px;
  padding: 0 12px;
  border-radius: var(--rb);
  background: rgba(244, 63, 94, 0.16);
  border: 1px solid rgba(251, 113, 133, 0.45);
  color: #fecdd3;
  font-size: 13px;
  font-weight: 800;
}}
.input {{
  width: 100%;
  height: 42px;
  padding: 0 12px;
  border-radius: var(--rb);
  border: 1px solid var(--line);
  background: var(--bg);
  color: var(--text);
  font-size: 15px;
  font-weight: 800;
  outline: none;
  font-variant-numeric: tabular-nums;
}}
.input:focus {{
  border-color: var(--p);
}}
.row {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}}
.chips {{
  display: flex;
  gap: 6px;
  overflow-x: auto;
  scrollbar-width: none;
  padding-bottom: 2px;
}}
.chips::-webkit-scrollbar {{
  display: none;
}}
.chip {{
  flex-shrink: 0;
  height: 28px;
  padding: 0 10px;
  border-radius: 99px;
  background: var(--elev);
  border: 1px solid var(--line);
  font-size: 11.5px;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
}}
#cr-wrap {{
  position: relative;
  width: 100%;
  height: 230px;
  border-radius: var(--rc);
  overflow: hidden;
  border: 1px solid var(--line);
  background: #060b16;
}}
#cr-cv {{
  display: block;
  width: 100%;
  height: 100%;
}}
#cr-hud-mult {{
  position: absolute;
  left: 0;
  right: 0;
  top: 22px;
  text-align: center;
  font-size: 40px;
  font-weight: 900;
  font-variant-numeric: tabular-nums;
  pointer-events: none;
}}
#cr-hud-sub {{
  position: absolute;
  left: 0;
  right: 0;
  top: 70px;
  text-align: center;
  font-size: 12px;
  font-weight: 800;
  color: var(--muted);
  pointer-events: none;
}}
.slot-btn {{
  height: 36px;
  border-radius: 12px;
  background: var(--elev);
  border: 1px solid var(--line);
  font-size: 12px;
  font-weight: 800;
}}
.slot-btn.act {{
  border-color: var(--p);
  background: rgba(56, 189, 248, 0.16);
}}
.list-item {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 13px;
  background: var(--elev);
  border: 1px solid var(--line);
  font-size: 12.5px;
}}
.door-grid {{
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}}
.door {{
  height: 46px;
  border-radius: 12px;
  background: var(--elev);
  border: 1px solid var(--line);
  font-size: 18px;
}}
#tabbar {{
  position: fixed;
  left: 10px;
  right: 10px;
  bottom: calc(8px + env(safe-area-inset-bottom));
  height: 60px;
  border-radius: 18px;
  background: rgba(15, 23, 42, 0.96);
  border: 1px solid var(--line);
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  padding: 4px;
  z-index: 20;
}}
.tab {{
  background: transparent;
  border-radius: 13px;
  color: var(--muted);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  font-size: 10.5px;
  font-weight: 800;
}}
.tab.act {{
  background: rgba(56, 189, 248, 0.14);
  color: var(--text);
}}
#toast {{
  position: fixed;
  left: 50%;
  bottom: calc(78px + env(safe-area-inset-bottom));
  transform: translateX(-50%);
  max-width: 88vw;
  padding: 9px 15px;
  border-radius: 99px;
  background: #0f172a;
  border: 1px solid var(--s);
  color: var(--text);
  font-size: 12px;
  font-weight: 800;
  text-align: center;
  z-index: 60;
  display: none;
  pointer-events: none;
}}
#toast.err {{
  border-color: var(--bad);
  color: #fecdd3;
}}
#modal-bg {{
  position: fixed;
  inset: 0;
  background: rgba(2, 6, 17, 0.8);
  display: none;
  align-items: flex-end;
  justify-content: center;
  z-index: 50;
}}
#modal-sheet {{
  width: 100%;
  max-width: 440px;
  max-height: 82vh;
  overflow-y: auto;
  border-radius: 22px 22px 0 0;
  background: var(--surf);
  border-top: 1px solid var(--line);
  padding: 16px 14px calc(20px + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  gap: 10px;
}}
.muted {{
  color: var(--muted);
  font-size: 12px;
  line-height: 1.35;
}}
.star {{
  color: var(--w);
  font-weight: 900;
}}
.hide {{
  display: none !important;
}}
</style>
</head>
<body>
<div id="app">
  <header id="topbar">
    <div class="brand">
      <div class="brand-dot">🐻</div>
      <span id="hdr-title">{title}</span>
    </div>
    <div class="bal-box">
      <span>⭐ <span id="bal-val">0</span></span>
      <button type="button" class="pill-cta" id="btn-open-topup">+</button>
    </div>
  </header>

  <main id="viewport">
    <div class="container" id="pane-home">
      <div class="grid-3">
        <button type="button" class="btn-soft" id="act-daily">🎁 Бонус</button>
        <button type="button" class="btn-soft" id="act-wheel">🎡 Колесо</button>
        <button type="button" class="btn-soft" id="act-quests">📋 Задания</button>
      </div>

      <div class="card">
        <div class="row">
          <b>LIVE-выигрыши</b>
          <span class="muted" id="online-lbl">Онлайн: —</span>
        </div>
        <div class="chips" id="live-chips">
          <span class="muted">Ожидаем события…</span>
        </div>
      </div>

      <div class="grid-2">
        <button type="button" class="mode-tile" data-open="crash">
          <b>🚀 Краш</b>
          <span>2 слота, автовывод и HMAC-SHA256</span>
        </button>
        <button type="button" class="mode-tile" data-open="tower">
          <b>🏰 Башня</b>
          <span>9 этажей · 3 двери · честный сид</span>
        </button>
        <button type="button" class="mode-tile" data-open="upgrade">
          <b>⬆️ Апгрейд</b>
          <span>Шанс до 95% · реальные подарки</span>
        </button>
        <button type="button" class="mode-tile" data-open="cases">
          <b>📦 Кейсы</b>
          <span>Базовый, редкий и легендарный</span>
        </button>
        <button type="button" class="mode-tile" data-open="dice">
          <b>🎲 Кости</b>
          <span>Дуэль 2 кубиков · выплата ×2.0</span>
        </button>
        <button type="button" class="mode-tile" data-open="arena">
          <b>🏟 Арена</b>
          <span>Общий банк до 4 участников</span>
        </button>
      </div>
    </div>

    <div class="container hide" id="pane-crash">
      <div class="row">
        <button type="button" class="btn-soft" style="width:auto;min-height:34px" data-open="home">← Меню</button>
        <span class="muted" id="cr-timer-lbl">Подключение…</span>
      </div>

      <div id="cr-wrap">
        <canvas id="cr-cv"></canvas>
        <div id="cr-hud-mult">1.00x</div>
        <div id="cr-hud-sub">Приём ставок</div>
      </div>

      <div class="chips" id="cr-hist"></div>

      <div class="grid-2">
        <button type="button" class="slot-btn act" id="cr-slot-0">Слот 1: пусто</button>
        <button type="button" class="slot-btn" id="cr-slot-1">Слот 2: пусто</button>
      </div>

      <div class="card">
        <div class="grid-2">
          <input class="input" id="cr-amt" type="number" inputmode="numeric" min="1" max="500" value="10" placeholder="Ставка ⭐">
          <input class="input" id="cr-auto" type="number" inputmode="decimal" step="0.1" min="1.1" max="24.99" value="2.0" placeholder="Автовывод x">
        </div>
        <button type="button" class="btn-primary" id="cr-main-btn">Сделать ставку</button>
        <button type="button" class="btn-danger hide" id="cr-cancel-btn">Отменить ставку</button>
      </div>

      <div class="card">
        <b>Ставки раунда</b>
        <div id="cr-bets-list" class="muted">Ставок пока нет</div>
      </div>
    </div>

    <div class="container hide" id="pane-bonuses">
      <div class="card">
        <b>🤝 Партнёрская программа</b>
        <span class="muted">+10 ⭐ за нового друга, +5 ⭐ другу на старт и 5% с пополнений.</span>
        <input class="input" id="ref-url" type="text" readonly>
        <div class="grid-2">
          <button type="button" class="btn-soft" id="btn-copy-ref">Копировать</button>
          <button type="button" class="btn-primary" id="btn-share-ref">Поделиться</button>
        </div>
      </div>

      <div class="card">
        <b>🎟 Промокод</b>
        <div class="row">
          <input class="input" id="promo-in" type="text" maxlength="20" placeholder="ВВЕДИ КОД" style="text-transform:uppercase">
          <button type="button" class="btn-primary" id="btn-promo" style="width:auto;min-width:116px">Применить</button>
        </div>
      </div>

      <div class="card">
        <b>🏆 Лидеры</b>
        <div id="lb-list" class="muted">Нажми «Обновить» для загрузки рейтинга.</div>
        <button type="button" class="btn-soft" id="btn-lb-reload">Обновить рейтинг</button>
      </div>
    </div>

    <div class="container hide" id="pane-profile">
      <div class="card">
        <div class="row">
          <div>
            <b id="prof-name" style="font-size:16px">Игрок</b>
            <div class="muted" id="prof-id">ID: —</div>
          </div>
          <span class="star" id="prof-stars" style="font-size:17px">0 ⭐</span>
        </div>
        <div class="grid-2">
          <button type="button" class="btn-primary" id="prof-topup">Пополнить</button>
          <button type="button" class="btn-soft" id="prof-withdraw">Вывод</button>
        </div>
      </div>

      <div class="card">
        <div class="row">
          <b>🎒 Инвентарь</b>
          <span class="muted" id="inv-count">0 шт.</span>
        </div>
        <div id="inv-box" class="muted">Подарков пока нет</div>
      </div>
    </div>
  </main>

  <nav id="tabbar">
    <button type="button" class="tab act" data-tab="home"><span>🏠</span><span>Игры</span></button>
    <button type="button" class="tab" data-tab="crash"><span>🚀</span><span>Краш</span></button>
    <button type="button" class="tab" data-tab="bonuses"><span>🎁</span><span>Бонусы</span></button>
    <button type="button" class="tab" data-tab="profile"><span>👤</span><span>Профиль</span></button>
  </nav>
</div>

<div id="modal-bg"><div id="modal-sheet"></div></div>
<div id="toast"></div>

<script>
(function () {{
  "use strict";
  var tg = (window.Telegram && window.Telegram.WebApp) ? window.Telegram.WebApp : {{
    initData: "",
    initDataUnsafe: {{}},
    ready: function () {{}},
    expand: function () {{}},
    openInvoice: function () {{}},
    openTelegramLink: function (u) {{ window.open(u, "_blank"); }}
  }};
  try {{
    tg.ready();
    tg.expand();
    if (tg.disableVerticalSwipes) tg.disableVerticalSwipes();
    if (tg.setBackgroundColor) tg.setBackgroundColor("{bg}");
    if (tg.setHeaderColor) tg.setHeaderColor("{bg}");
  }} catch (e) {{}}

  var BOT_NAME = "{bot_user}";
  var API = (location.protocol === "http:" || location.protocol === "https:") ? location.origin : "";
  var state = {{ stars: 0, inv: [], uid: "0", name: "Игрок" }};
  var activePane = "home";
  var activeSlot = 0;
  var crData = null;
  var crSrvDelta = 0;
  var crPollBusy = false;
  var toastTm = null;

  function $(id) {{ return document.getElementById(id); }}
  function esc(s) {{
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {{
      return {{"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}}[c];
    }});
  }}
  function toast(msg, err) {{
    var el = $("toast");
    if (!el) return;
    el.textContent = String(msg || "");
    el.className = err ? "err" : "";
    el.style.display = "block";
    clearTimeout(toastTm);
    toastTm = setTimeout(function () {{ el.style.display = "none"; }}, err ? 2600 : 1900);
  }}
  function post(ep, body) {{
    var payload = Object.assign({{ initData: tg.initData || "" }}, body || {{}});
    return fetch(API + ep, {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify(payload)
    }}).then(function (r) {{ return r.json(); }}).catch(function () {{ return null; }});
  }}
  function get(ep) {{
    return fetch(API + ep).then(function (r) {{ return r.json(); }}).catch(function () {{ return null; }});
  }}
  function openSheet(html) {{
    var bgEl = $("modal-bg");
    var sh = $("modal-sheet");
    if (!bgEl || !sh) return;
    sh.innerHTML = html + '<button type="button" class="btn-soft" id="sheet-close">Закрыть</button>';
    bgEl.style.display = "flex";
    $("sheet-close").onclick = function () {{ bgEl.style.display = "none"; }};
  }}
  $("modal-bg").addEventListener("click", function (ev) {{
    if (ev.target === $("modal-bg")) $("modal-bg").style.display = "none";
  }});

  function syncHud() {{
    $("bal-val").textContent = String(state.stars);
    $("prof-stars").textContent = state.stars + " ⭐";
    $("prof-name").textContent = state.name;
    $("prof-id").textContent = "ID: " + state.uid;
    $("ref-url").value = "https://t.me" + BOT_NAME + "?start=" + state.uid;
    var inv = Array.isArray(state.inv) ? state.inv : [];
    $("inv-count").textContent = inv.length + " шт.";
    if (!inv.length) {{
      $("inv-box").innerHTML = '<span class="muted">Подарков пока нет</span>';
    }} else {{
      $("inv-box").innerHTML = inv.map(function (gid) {{
        var id = esc(typeof gid === "object" ? (gid.g || gid.id) : gid);
        return (
          '<div class="list-item">' +
            '<span>🎁 ' + id + '</span>' +
            '<div class="row" style="gap:6px">' +
              '<button type="button" class="chip" data-sell="' + id + '">Продать</button>' +
              '<button type="button" class="chip" data-wdgift="' + id + '">Вывод</button>' +
            '</div>' +
          '</div>'
        );
      }}).join("");
    }}
  }}

  function setPane(name) {{
    activePane = name;
    ["home", "crash", "bonuses", "profile"].forEach(function (k) {{
      var el = $("pane-" + k);
      if (el) el.classList.toggle("hide", k !== name);
    }});
    document.querySelectorAll("#tabbar .tab").forEach(function (t) {{
      t.classList.toggle("act", t.getAttribute("data-tab") === name);
    }});
    $("viewport").scrollTop = 0;
    if (name === "bonuses") loadLeaders();
    if (name === "crash") pollCrash();
  }}

  function syncUser() {{
    var u = tg.initDataUnsafe && tg.initDataUnsafe.user;
    if (u) {{
      state.uid = String(u.id || "0");
      state.name = String(u.first_name || "Игрок");
    }}
    syncHud();
    if (!tg.initData) return;
    post("/api/sync", {{ best: 0 }}).then(function (r) {{
      if (r && r.ok && r.you) {{
        state.stars = Number(r.you.stars || 0);
        state.inv = Array.isArray(r.you.inv) ? r.you.inv : [];
        if (r.online != null) $("online-lbl").textContent = "Онлайн: " + r.online;
        syncHud();
      }}
    }});
  }}

  function loadLive() {{
    get("/api/live_wins").then(function (r) {{
      var box = $("live-chips");
      if (!box || !r || !r.ok || !Array.isArray(r.items) || !r.items.length) return;
      box.innerHTML = r.items.slice(-12).reverse().map(function (it) {{
        return '<span class="chip">' + esc(it.icon || "⭐") + " " + esc(it.label || "") + "</span>";
      }}).join("");
    }});
  }}

  function loadLeaders() {{
    get("/api/leaderboard").then(function (r) {{
      var el = $("lb-list");
      if (!el || !r || !r.ok || !Array.isArray(r.top)) return;
      el.innerHTML = r.top.slice(0, 10).map(function (pl, i) {{
        var wTxt = pl.wallet == null ? "•••" : (pl.wallet + " ⭐");
        return (
          '<div class="list-item">' +
            "<span>#" + (i + 1) + " " + esc(pl.name) + "</span>" +
            '<span class="star">' + esc(wTxt) + "</span>" +
          "</div>"
        );
      }}).join("");
    }});
  }}

  function pollCrash() {{
    if (crPollBusy || activePane !== "crash") return;
    crPollBusy = true;
    post("/api/crash/state", {{}}).then(function (r) {{
      crPollBusy = false;
      if (!r || !r.ok) return;
      crData = r;
      crSrvDelta = Number(r.now || Date.now()) - Date.now();
      if (r.wallet != null) {{
        state.stars = Number(r.wallet);
        syncHud();
      }}
      renderCrashUi();
    }});
  }}

  function renderCrashUi() {{
    if (!crData) return;
    var slots = Array.isArray(crData.mySlots) ? crData.mySlots : [crData.me || null, null];
    [0, 1].forEach(function (i) {{
      var b = $("cr-slot-" + i);
      var sl = slots[i];
      b.classList.toggle("act", i === activeSlot);
      b.textContent = !sl
        ? ("Слот " + (i + 1) + ": пусто")
        : (sl.cash
            ? ("Слот " + (i + 1) + ": ✓ " + Number(sl.mult).toFixed(2) + "x")
            : ("Слот " + (i + 1) + ": " + sl.amt + " ⭐"));
    }});

    var cur = slots[activeSlot];
    var btn = $("cr-main-btn");
    var cancelBtn = $("cr-cancel-btn");
    if (crData.phase === "bet") {{
      btn.disabled = !!cur;
      btn.textContent = cur ? ("Ставка принята: " + cur.amt + " ⭐") : "Сделать ставку";
      cancelBtn.classList.toggle("hide", !(cur && !cur.cash));
    }} else {{
      cancelBtn.classList.add("hide");
      if (cur && !cur.cash) {{
        btn.disabled = false;
        btn.textContent = "Забрать " + Number(crData.mult || 1).toFixed(2) + "x";
      }} else {{
        btn.disabled = true;
        btn.textContent = cur ? ("Забрано " + Number(cur.mult).toFixed(2) + "x") : "Ракета в полёте";
      }}
    }}

    var hist = Array.isArray(crData.hist) ? crData.hist : [];
    var proofs = Array.isArray(crData.proofs) ? crData.proofs : [];
    $("cr-hist").innerHTML = hist.slice(0, 16).map(function (v, idx) {{
      var num = Number(v || 1);
      var col = num < 2 ? "#38bdf8" : (num < 5 ? "#4ade80" : (num < 10 ? "#fb923c" : "#facc15"));
      return (
        '<button type="button" class="chip" data-pidx="' + idx + '" style="color:' + col + '">' +
          num.toFixed(2) + "x" +
        "</button>"
      );
    }}).join("");

    $("cr-hist").onclick = function (ev) {{
      var ch = ev.target && ev.target.closest ? ev.target.closest("[data-pidx]") : null;
      if (!ch) return;
      var pf = proofs[Number(ch.getAttribute("data-pidx"))];
      if (!pf) return;
      openSheet(
        "<b>Проверка раунда #" + esc(pf.idx) + "</b>" +
        '<div class="muted" style="word-break:break-all">' +
          "Исход: <b>" + Number(pf.mult).toFixed(2) + "x</b><br>" +
          "Метка: " + esc(pf.tag) + "<br><br>" +
          "HMAC-SHA256:<br>" + esc(pf.digest) +
        "</div>"
      );
    }};

    var bets = Array.isArray(crData.bets) ? crData.bets : [];
    $("cr-bets-list").innerHTML = bets.length
      ? bets.map(function (b) {{
          return (
            '<div class="list-item">' +
              "<span>" + esc(b.name) + " · " + b.amt + " ⭐</span>" +
              "<span>" + (b.cash ? (Number(b.mult).toFixed(2) + "x ✓") : "в игре") + "</span>" +
            "</div>"
          );
        }}).join("")
      : "Ставок пока нет";
  }}

  function drawCrashFrame() {{
    if (activePane === "crash") {{
      var cv = $("cr-cv");
      var wrap = $("cr-wrap");
      if (cv && wrap) {{
        var dpr = Math.min(2, window.devicePixelRatio || 1);
        var w = wrap.clientWidth || 320;
        var h = wrap.clientHeight || 230;
        if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {{
          cv.width = Math.round(w * dpr);
          cv.height = Math.round(h * dpr);
        }}
        var c = cv.getContext("2d");
        c.setTransform(dpr, 0, 0, dpr, 0, 0);
        c.clearRect(0, 0, w, h);
        var m = 1.0;
        var phase = crData ? crData.phase : "bet";
        if (crData && phase === "fly") {{
          var elapsed = Math.max(0, (Date.now() + crSrvDelta) - (crData.start + 10000));
          m = Math.min(25, Math.max(1, Math.floor((Math.exp(0.085 * (elapsed / 1000)) + 1e-9) * 100) / 100));
          $("cr-hud-mult").textContent = m.toFixed(2) + "x";
          $("cr-hud-mult").style.color = m < 2 ? "#38bdf8" : (m < 5 ? "#4ade80" : "#facc15");
          $("cr-hud-sub").textContent = "Полёт";
          $("cr-timer-lbl").textContent = "Полёт раунда #" + crData.idx;
        }} else if (crData) {{
          var leftSec = Math.max(0, Math.ceil(Number(crData.left || 0) / 1000));
          $("cr-hud-mult").textContent = leftSec + " с";
          $("cr-hud-mult").style.color = "#f8fafc";
          $("cr-hud-sub").textContent = "Приём ставок";
          $("cr-timer-lbl").textContent = "До взлёта: " + leftSec + " с";
        }}
        var prog = phase === "fly" ? Math.min(1, Math.log(m) / Math.log(25)) : 0;
        var sx = 24;
        var sy = h - 22;
        var ex = sx + (w - 56) * prog;
        var ey = sy - (h - 62) * Math.pow(prog, 0.78);
        c.strokeStyle = phase === "fly" ? "#38bdf8" : "rgba(148,163,184,0.35)";
        c.lineWidth = 3.5;
        c.lineCap = "round";
        c.beginPath();
        c.moveTo(sx, sy);
        c.quadraticCurveTo(sx + (ex - sx) * 0.6, sy, ex, ey);
        c.stroke();
        c.fillStyle = "#fde047";
        c.beginPath();
        c.arc(ex, ey, 6, 0, Math.PI * 2);
        c.fill();
      }}
    }}
    requestAnimationFrame(drawCrashFrame);
  }}

  $("cr-slot-0").onclick = function () {{ activeSlot = 0; renderCrashUi(); }};
  $("cr-slot-1").onclick = function () {{ activeSlot = 1; renderCrashUi(); }};
  $("cr-main-btn").onclick = function () {{
    if (!crData) return;
    if (crData.phase === "bet") {{
      var amt = Math.max(1, Math.min(500, parseInt($("cr-amt").value, 10) || 10));
      var autoVal = parseFloat($("cr-auto").value);
      var auto = isFinite(autoVal) && autoVal >= 1.1 ? Math.min(24.99, autoVal) : null;
      post("/api/crash/bet", {{ amount: amt, auto: auto, slot: activeSlot }}).then(function (r) {{
        if (r && r.ok) {{
          state.stars = r.stars;
          syncHud();
          toast("Ставка принята: " + amt + " ⭐");
          pollCrash();
        }} else {{
          toast("Ошибка: " + ((r && r.error) || "сеть"), true);
        }}
      }});
    }} else {{
      post("/api/crash/cashout", {{ idx: crData.idx, slot: activeSlot }}).then(function (r) {{
        if (r && r.ok) {{
          state.stars = r.stars;
          syncHud();
          toast("Забрано +" + r.win + " ⭐ (" + Number(r.mult).toFixed(2) + "x)");
          pollCrash();
        }} else {{
          toast("Не успел забрать", true);
        }}
      }});
    }}
  }};
  $("cr-cancel-btn").onclick = function () {{
    post("/api/crash/cancel", {{ slot: activeSlot }}).then(function (r) {{
      if (r && r.ok) {{
        state.stars = r.stars;
        syncHud();
        toast("Ставка отменена");
        pollCrash();
      }}
    }});
  }};

  document.addEventListener("click", function (ev) {{
    var tab = ev.target.closest("[data-tab]");
    if (tab) {{ setPane(tab.getAttribute("data-tab")); return; }}
    var open = ev.target.closest("[data-open]");
    if (open) {{
      var target = open.getAttribute("data-open");
      if (target === "home" || target === "crash") {{ setPane(target); return; }}
      if (target === "cases") {{
        openSheet(
          "<b>📦 Кейсы</b>" +
          '<button type="button" class="btn-soft" data-case="basic">Обычный · 25 ⭐</button>' +
          '<button type="button" class="btn-soft" data-case="rare">Редкий · 100 ⭐</button>' +
          '<button type="button" class="btn-primary" data-case="legend">Легендарный · 500 ⭐</button>'
        );
      }} else if (target === "dice") {{
        openSheet(
          "<b>🎲 Кости (выплата ×2.0)</b>" +
          '<input class="input" id="sh-dice-bet" type="number" min="1" max="100" value="10" placeholder="Ставка 1–100 ⭐">' +
          '<button type="button" class="btn-primary" id="sh-dice-go">Бросить кубики</button>'
        );
        $("sh-dice-go").onclick = function () {{
          var bet = Math.max(1, Math.min(100, parseInt($("sh-dice-bet").value, 10) || 10));
          post("/api/dice", {{ bet: bet }}).then(function (r) {{
            if (!r || !r.ok) {{ toast("Ошибка броска", true); return; }}
            state.stars = r.stars;
            syncHud();
            toast(
              r.result === "win"
                ? ("Победа +" + r.win + " ⭐ (" + r.you + ":" + r.bot + ")")
                : ("Минус −" + bet + " ⭐ (" + r.you + ":" + r.bot + ")"),
              r.result !== "win"
            );
          }});
        }};
      }} else if (target === "upgrade") {{
        openSheet(
          "<b>⬆️ Апгрейд подарков</b>" +
          '<input class="input" id="sh-upg-bet" type="number" min="1" max="100" value="10" placeholder="Ставка 1–100 ⭐">' +
          '<button type="button" class="btn-primary" id="sh-upg-go">Апгрейд на Мишку (18 ⭐)</button>'
        );
        $("sh-upg-go").onclick = function () {{
          var st = Math.max(1, Math.min(100, parseInt($("sh-upg-bet").value, 10) || 10));
          post("/api/upgrade/roll", {{ stake: st, gift_id: "5170233102089322756" }}).then(function (r) {{
            if (!r || !r.ok) {{ toast("Ошибка апгрейда", true); return; }}
            state.stars = r.stars;
            if (r.win && r.gift) state.inv.push(r.gift.id);
            syncHud();
            toast(r.win ? ("Выигран подарок: " + r.gift.name) : "Не повезло", !r.win);
          }});
        }};
      }} else if (target === "tower") {{
        openSheet(
          "<b>🏰 Башня (9 этажей)</b>" +
          '<input class="input" id="sh-tw-bet" type="number" min="1" max="500" value="10" placeholder="Ставка 1–500 ⭐">' +
          '<button type="button" class="btn-primary" id="sh-tw-start">Начать раунд</button>' +
          '<div class="door-grid">' +
            '<button type="button" class="door" data-door="0">🚪</button>' +
            '<button type="button" class="door" data-door="1">🚪</button>' +
            '<button type="button" class="door" data-door="2">🚪</button>' +
          "</div>" +
          '<button type="button" class="btn-soft" id="sh-tw-cash">Забрать выигрыш</button>'
        );
        $("sh-tw-start").onclick = function () {{
          post("/api/tower/start", {{ bet: parseInt($("sh-tw-bet").value, 10) || 10 }}).then(function (r) {{
            if (r && r.ok) {{ state.stars = r.stars; syncHud(); toast("Башня запущена"); }}
            else toast("Ошибка старта", true);
          }});
        }};
        $("sh-tw-cash").onclick = function () {{
          post("/api/tower/cashout", {{}}).then(function (r) {{
            if (r && r.ok) {{ state.stars = r.stars; syncHud(); toast("Забрано +" + r.win + " ⭐"); }}
            else toast("Нечего забирать", true);
          }});
        }};
      }} else if (target === "arena") {{
        openSheet(
          "<b>🏟 Арена (10–500 ⭐)</b>" +
          '<input class="input" id="sh-ar-bet" type="number" min="10" max="500" value="10" placeholder="Ставка 10–500 ⭐">' +
          '<button type="button" class="btn-primary" id="sh-ar-go">Войти в раунд</button>'
        );
        $("sh-ar-go").onclick = function () {{
          post("/api/arena/bet", {{ stake: parseInt($("sh-ar-bet").value, 10) || 10 }}).then(function (r) {{
            if (r && r.ok) {{ state.stars = r.stars; syncHud(); toast("Место занято"); }}
            else toast("Ошибка входа", true);
          }});
        }};
      }}
      return;
    }}

    var caseBtn = ev.target.closest("[data-case]");
    if (caseBtn) {{
      post("/api/case/open", {{ tier: caseBtn.getAttribute("data-case") }}).then(function (r) {{
        if (!r || !r.ok) {{ toast("Недостаточно звёзд", true); return; }}
        state.stars = r.stars;
        syncHud();
        toast(r.win > 0 ? ("Выигрыш: +" + r.win + " ⭐") : "Пусто", r.win <= 0);
      }});
      return;
    }}

    var door = ev.target.closest("[data-door]");
    if (door) {{
      post("/api/tower/pick", {{ door: Number(door.getAttribute("data-door")) }}).then(function (r) {{
        if (!r || !r.ok) {{ toast("Сначала начни раунд", true); return; }}
        if (r.boom) toast("Ловушка на этаже " + (r.floor + 1), true);
        else {{
          if (r.stars != null) {{ state.stars = r.stars; syncHud(); }}
          toast("Этаж пройден: " + Number(r.mult).toFixed(2) + "x");
        }}
      }});
      return;
    }}

    var sell = ev.target.closest("[data-sell]");
    if (sell) {{
      post("/api/inv/sell", {{ gift_id: sell.getAttribute("data-sell") }}).then(function (r) {{
        if (r && r.ok) {{
          state.stars = r.stars;
          state.inv = r.inv || [];
          syncHud();
          toast("Продано +" + r.sold + " ⭐");
        }}
      }});
      return;
    }}

    var wdg = ev.target.closest("[data-wdgift]");
    if (wdg) {{
      post("/api/request", {{ req: {{ type: "gift", id: wdg.getAttribute("data-wdgift"), gift: "Подарок" }} }}).then(function (r) {{
        if (r && r.ok) {{ syncUser(); toast("Заявка на вывод подарка отправлена"); }}
      }});
    }}
  }});

  function openTopup() {{
    openSheet(
      "<b>⭐ Пополнение (1–500 ⭐)</b>" +
      '<input class="input" id="sh-tu" type="number" min="1" max="500" value="50" placeholder="Сумма 1–500 ⭐">' +
      '<button type="button" class="btn-primary" id="sh-tu-go">Оплатить Telegram Stars</button>'
    );
    $("sh-tu-go").onclick = function () {{
      var n = Math.max(1, Math.min(500, parseInt($("sh-tu").value, 10) || 50));
      post("/api/topup", {{ stars: n }}).then(function (r) {{
        if (r && r.ok && r.invoice) tg.openInvoice(r.invoice);
        else toast("Оплата временно недоступна", true);
      }});
    }};
  }}

  function openWithdraw() {{
    openSheet(
      "<b>💸 Вывод звёзд (50–1000 ⭐)</b>" +
      '<input class="input" id="sh-wd" type="number" min="50" max="1000" value="50" placeholder="Сумма 50–1000 ⭐">' +
      '<button type="button" class="btn-primary" id="sh-wd-go">Отправить заявку</button>'
    );
    $("sh-wd-go").onclick = function () {{
      var n = Math.max(50, Math.min(1000, parseInt($("sh-wd").value, 10) || 50));
      post("/api/request", {{ req: {{ type: "stars", n: n }} }}).then(function (r) {{
        if (r && r.ok) {{ syncUser(); toast("Заявка на " + n + " ⭐ создана"); }}
        else toast("Не хватает звёзд", true);
      }});
    }};
  }}

  $("btn-open-topup").onclick = openTopup;
  $("prof-topup").onclick = openTopup;
  $("prof-withdraw").onclick = openWithdraw;
  $("btn-lb-reload").onclick = loadLeaders;

  $("act-daily").onclick = function () {{
    post("/api/bonus/daily", {{}}).then(function (r) {{
      if (r && r.ok) {{ state.stars = r.stars; syncHud(); toast("Бонус дня: +" + r.reward + " ⭐"); }}
      else toast("Бонус уже получен сегодня", true);
    }});
  }};

  $("act-wheel").onclick = function () {{
    post("/api/bonus/wheel", {{}}).then(function (r) {{
      if (r && r.ok) {{ state.stars = r.stars; syncHud(); toast("Колесо: +" + r.reward + " ⭐"); }}
      else toast("Спин уже использован сегодня", true);
    }});
  }};

  $("act-quests").onclick = function () {{
    post("/api/quests", {{}}).then(function (r) {{
      if (!r || !r.ok) {{ toast("Задания недоступны", true); return; }}
      openSheet(
        "<b>📋 Задания дня</b>" +
        (r.qs || []).map(function (q) {{
          return (
            '<div class="list-item">' +
              "<span>" + esc(q.txt) + "</span>" +
              "<span>" + (q.done ? "✓" : (q.prog + "/" + q.goal)) + "</span>" +
            "</div>"
          );
        }}).join("")
      );
    }});
  }};

  $("btn-copy-ref").onclick = function () {{
    var val = $("ref-url").value;
    if (navigator.clipboard) navigator.clipboard.writeText(val).catch(function () {{}});
    toast("Ссылка скопирована");
  }};

  $("btn-share-ref").onclick = function () {{
    var shareBase = ["https:/", "t.me", "share", "url"].join("/");
    tg.openTelegramLink(shareBase + "?url=" + encodeURIComponent($("ref-url").value));
  }};

  $("btn-promo").onclick = function () {{
    var code = ($("promo-in").value || "").trim().toUpperCase();
    if (!code) return;
    post("/api/promo", {{ code: code }}).then(function (r) {{
      if (r && r.ok) {{ $("promo-in").value = ""; syncUser(); toast("Промокод: +" + r.reward + " ⭐"); }}
      else toast("Код не найден или уже использован", true);
    }});
  }};

  syncUser();
  loadLive();
  setInterval(function () {{
    if (document.hidden) return;
    if (activePane === "crash") pollCrash();
  }}, 450);
  setInterval(function () {{
    if (!document.hidden && activePane === "home") loadLive();
  }}, 5000);
  requestAnimationFrame(drawCrashFrame);
}})();
</script>
</body>
</html>
"""


def backup_file(path: Path) -> None:
    if not path.is_file():
        return
    stamp = time.strftime("%Y%m%d_%H%M%S")
    shutil.copy2(path, path.with_name(f"{path.name}.{stamp}.bak"))


def verify_js(html_text: str) -> None:
    node = shutil.which("node")
    if not node:
        print(" - node не найден, проверка JS пропущена")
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
    print(f" - JS проверен: {len(blocks)} блок(ов), ошибок нет")


def rebuild_bot(path: Path) -> None:
    if not path.is_file():
        print(" - bot.py не найден, пропущен")
        return
    text = path.read_text(encoding="utf-8")
    updated = text.replace(
        "        if calc != given_hash:\n            return None",
        "        if not hmac.compare_digest(calc, given_hash):\n            return None",
    )
    if updated != text:
        backup_file(path)
        path.write_text(updated, encoding="utf-8")
        print(" - bot.py обновлён")
    else:
        print(" - bot.py уже соответствует актуальным эндпоинтам и HMAC")
    py_compile.compile(str(path), doraise=True)
    print(" - Python синтаксис bot.py: OK")


def main() -> None:
    root = Path(__file__).resolve().parent
    note = " ".join(sys.argv[1:]).strip()
    if note:
        CONFIG["note"] = note

    idx = root / "index.html"
    backup_file(idx)
    html_out = build_clean_html(CONFIG)
    verify_js(html_out)
    idx.write_text(html_out, encoding="utf-8")
    print(f" - index.html пересобран с нуля ({len(html_out)} байт)")

    amvera = root / "amvera.yml"
    backup_file(amvera)
    amvera.write_text(AMVERA_YAML, encoding="utf-8")
    print(" - amvera.yml пересобран (singleton: true, /data, порт 8080)")

    reqs = root / "requirements.txt"
    backup_file(reqs)
    reqs.write_text(REQUIREMENTS_TXT, encoding="utf-8")
    print(" - requirements.txt пересобран")

    rebuild_bot(root / "bot.py")
    print(f"Готово: {CONFIG['note']}")


if __name__ == "__main__":
    main()
