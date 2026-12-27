import py_compile
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

FORBIDDEN_PATTERNS = (
    r"Element\.prototype\.innerHTML",
    r"Node\.prototype\.textContent",
    r"HTMLInputElement\.prototype\.value",
    r"Storage\.prototype\.setItem",
    r"window\.setInterval\s*=",
)

JUNK_PATTERNS = (
    "*.bak",
    "*.tmp",
    "*.orig",
    "*.swp",
    "*.swo",
    "*.pyc",
    "*.pyo",
    "*.log",
    ".DS_Store",
    "Thumbs.db",
    "maintenance.json",
)
JUNK_DIRS = ("__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".cache")

CLEAN_INDEX_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
<title>Mishka Game</title>
<style>
:root {
  --bg: #070d19;
  --card: #10192b;
  --card-hi: #16233b;
  --line: rgba(125, 211, 252, 0.2);
  --accent: linear-gradient(125deg, #34d399 0%, #38bdf8 52%, #a78bfa 100%);
  --gold: #fde68a;
  --ok: #6ee7b7;
  --err: #fda4af;
  --text: #f1f5f9;
  --sub: #94a3b8;
  --ink: #06131f;
}
* { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
html, body {
  margin: 0;
  padding: 0;
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  user-select: none;
}
input { user-select: text; -webkit-user-select: text; }
button {
  font-family: inherit;
  cursor: pointer;
  touch-action: manipulation;
  border: none;
}
button:disabled { opacity: 0.55; cursor: default; }
button:active:not(:disabled) { transform: scale(0.97); }

#m260-shell {
  position: fixed;
  inset: 0;
  display: flex;
  flex-direction: column;
  background:
    radial-gradient(ellipse 75% 42% at 18% 0%, rgba(52, 211, 153, 0.16), transparent 62%),
    radial-gradient(ellipse 72% 44% at 86% 6%, rgba(56, 189, 248, 0.18), transparent 64%),
    var(--bg);
}
#topbar {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: calc(10px + env(safe-area-inset-top)) 14px 10px;
  background: rgba(8, 14, 28, 0.92);
  border-bottom: 1px solid var(--line);
}
.top-left { display: flex; align-items: center; gap: 8px; }
.logo {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  background: #13233f;
  border: 1px solid var(--line);
}
.bal-pill {
  height: 34px;
  padding: 0 4px 0 11px;
  border-radius: 99px;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--card-hi);
  border: 1px solid var(--line);
  font-size: 13px;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
}
.btn-accent {
  background: var(--accent);
  color: var(--ink);
  font-weight: 900;
  border-radius: 99px;
  padding: 8px 14px;
  font-size: 13px;
}
.btn-sec {
  background: var(--card-hi);
  color: var(--text);
  border: 1px solid var(--line);
  font-weight: 800;
  border-radius: 99px;
  padding: 8px 14px;
  font-size: 13px;
}
.btn-danger {
  background: rgba(244, 63, 94, 0.22);
  color: var(--err);
  border: 1px solid rgba(251, 113, 133, 0.45);
  font-weight: 800;
  border-radius: 99px;
  padding: 8px 14px;
  font-size: 13px;
}
.top-plus { height: 26px; padding: 0 10px; font-size: 11.5px; }
.ava-btn {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: var(--card-hi);
  border: 1px solid rgba(254, 240, 138, 0.45);
  font-size: 17px;
  display: flex;
  align-items: center;
  justify-content: center;
}

#scroll-body {
  flex: 1;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding: 12px 14px calc(86px + env(safe-area-inset-bottom));
}
.pane {
  display: none;
  flex-direction: column;
  gap: 10px;
  max-width: 420px;
  margin: 0 auto;
}
.pane.act { display: flex; }

.card {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 13px 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.grid3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 7px; }
.game-tile {
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: 18px;
  padding: 14px;
  color: var(--text);
  display: flex;
  align-items: center;
  justify-content: space-between;
  text-align: left;
  width: 100%;
}
.game-tile b { display: block; font-size: 16px; margin-bottom: 2px; }
.game-tile small { color: var(--sub); font-size: 12px; }
.game-ico { font-size: 30px; flex-shrink: 0; }

#live-row {
  display: flex;
  align-items: center;
  gap: 8px;
  min-height: 44px;
}
#live-badge {
  flex-shrink: 0;
  padding: 6px 10px;
  border-radius: 12px;
  background: rgba(56, 189, 248, 0.16);
  border: 1px solid rgba(56, 189, 248, 0.4);
  font-size: 10px;
  font-weight: 900;
  color: #7dd3fc;
}
#live-list {
  flex: 1;
  display: flex;
  gap: 7px;
  overflow-x: auto;
  scrollbar-width: none;
}
#live-list::-webkit-scrollbar { display: none; }
.live-chip {
  flex-shrink: 0;
  padding: 6px 10px;
  border-radius: 12px;
  background: var(--card-hi);
  border: 1px solid var(--line);
  font-size: 11.5px;
  font-weight: 800;
  white-space: nowrap;
}

#tabbar {
  position: fixed;
  left: 10px;
  right: 10px;
  bottom: calc(8px + env(safe-area-inset-bottom));
  height: 60px;
  border-radius: 20px;
  background: rgba(11, 18, 34, 0.96);
  border: 1px solid var(--line);
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  align-items: center;
  padding: 0 4px;
  z-index: 20;
}
.tab-btn {
  background: transparent;
  color: var(--sub);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  font-size: 10px;
  font-weight: 800;
  height: 48px;
  border-radius: 14px;
}
.tab-btn .ic { font-size: 17px; }
.tab-btn.act { color: var(--text); background: rgba(56, 189, 248, 0.14); }
.tab-center {
  background: var(--accent);
  color: var(--ink);
  height: 44px;
  margin: 0 4px;
  border-radius: 14px;
}

.overlay {
  position: fixed;
  inset: 0;
  z-index: 40;
  display: none;
  flex-direction: column;
  background: var(--bg);
  padding: calc(12px + env(safe-area-inset-top)) 14px calc(18px + env(safe-area-inset-bottom));
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
}
.overlay.open { display: flex; }
.ov-inner {
  width: 100%;
  max-width: 420px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.ov-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.ov-head h2 { margin: 0; font-size: 19px; }
.close-x {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  background: var(--card-hi);
  color: var(--text);
  border: 1px solid var(--line);
  font-size: 16px;
  font-weight: 900;
}

.field {
  width: 100%;
  height: 40px;
  border-radius: 12px;
  border: 1px solid var(--line);
  background: #060b16;
  color: var(--text);
  padding: 0 12px;
  font-size: 15px;
  font-weight: 800;
  text-align: center;
  outline: none;
}
.chips { display: flex; gap: 6px; flex-wrap: wrap; }
.chip {
  height: 30px;
  padding: 0 10px;
  border-radius: 99px;
  background: var(--card-hi);
  border: 1px solid var(--line);
  color: var(--text);
  font-size: 12px;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
}
.chip.act { background: var(--accent); color: var(--ink); border-color: transparent; }

#cr-canvas {
  width: 100%;
  height: 210px;
  border-radius: 16px;
  background: #060c1a;
  border: 1px solid var(--line);
  display: block;
}
.cr-wrap { position: relative; }
#cr-mult {
  position: absolute;
  left: 0;
  right: 0;
  top: 18px;
  text-align: center;
  font-size: 38px;
  font-weight: 900;
  font-variant-numeric: tabular-nums;
  pointer-events: none;
}
#cr-status {
  position: absolute;
  left: 0;
  right: 0;
  top: 64px;
  text-align: center;
  font-size: 12px;
  font-weight: 800;
  color: var(--sub);
  pointer-events: none;
}
.list-box {
  display: flex;
  flex-direction: column;
  gap: 6px;
  max-height: 210px;
  overflow-y: auto;
}
.list-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 12px;
  background: var(--card-hi);
  border: 1px solid rgba(148, 163, 184, 0.14);
  font-size: 12.5px;
}

.tw-grid { display: flex; flex-direction: column-reverse; gap: 5px; }
.tw-row { display: grid; grid-template-columns: 24px 1fr 1fr 1fr; gap: 6px; align-items: center; }
.tw-door {
  height: 34px;
  border-radius: 10px;
  background: var(--card-hi);
  border: 1px solid var(--line);
  color: var(--text);
  font-weight: 800;
}
.tw-door.cur { border-color: #38bdf8; }
.tw-door.ok { background: rgba(16, 185, 129, 0.25); border-color: #34d399; }
.tw-door.boom { background: rgba(244, 63, 94, 0.28); border-color: #fb7185; }

#runner-layer {
  position: fixed;
  inset: 0;
  z-index: 50;
  display: none;
  background: #8ec9f5;
}
#runner-layer.open { display: block; }
#runner-hud {
  position: fixed;
  top: calc(10px + env(safe-area-inset-top));
  left: 12px;
  right: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  z-index: 52;
  pointer-events: none;
}
.rh-pill {
  background: rgba(7, 13, 25, 0.72);
  color: #fff;
  padding: 7px 12px;
  border-radius: 99px;
  font-size: 13px;
  font-weight: 900;
  pointer-events: auto;
}
#runner-over {
  position: fixed;
  inset: 0;
  z-index: 54;
  display: none;
  align-items: center;
  justify-content: center;
  background: rgba(6, 11, 22, 0.76);
  padding: 18px;
}
#runner-over.open { display: flex; }

#maint-overlay {
  position: fixed;
  inset: 0;
  z-index: 120;
  display: none;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: rgba(6, 11, 22, 0.94);
}
#maint-overlay.open { display: flex; }

#toast {
  position: fixed;
  top: calc(14px + env(safe-area-inset-top));
  left: 50%;
  transform: translateX(-50%);
  z-index: 130;
  display: none;
  padding: 9px 16px;
  border-radius: 99px;
  background: #10203a;
  border: 1px solid var(--ok);
  color: var(--text);
  font-size: 12.5px;
  font-weight: 800;
  max-width: 90vw;
  text-align: center;
  pointer-events: none;
}
#toast.err { border-color: var(--err); }
.switch-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 0;
  font-size: 13px;
  font-weight: 700;
}
.switch-row input { width: 38px; height: 20px; accent-color: #34d399; }
</style>
</head>
<body>
<div id="m260-shell">
  <header id="topbar">
    <div class="top-left">
      <div class="logo">🐻</div>
      <div class="bal-pill">
        <span>⭐ <span id="top-stars">0</span></span>
        <button type="button" class="btn-accent top-plus" id="btn-top-topup">Пополнить</button>
      </div>
    </div>
    <button type="button" class="ava-btn" id="btn-top-ava" aria-label="Профиль">❄️</button>
  </header>

  <main id="scroll-body">
    <section class="pane act" data-pane="games">
      <div id="live-row">
        <span id="live-badge">LIVE</span>
        <div id="live-list"><span class="live-chip">Загрузка ленты…</span></div>
      </div>
      <button type="button" class="game-tile" data-open="crash">
        <div><b>🚀 Краш</b><small>Полёт до 25.00x · 2 слота ставок</small></div>
        <span class="game-ico">📈</span>
      </button>
      <button type="button" class="game-tile" data-open="tower">
        <div><b>🏰 Башня</b><small>9 этажей · 3 двери · джекпот 16730.55x</small></div>
        <span class="game-ico">🗝️</span>
      </button>
      <button type="button" class="game-tile" data-open="arena">
        <div><b>🏟 Арена</b><small>Общий банк звёзд против игроков</small></div>
        <span class="game-ico">⚔️</span>
      </button>
      <button type="button" class="game-tile" data-open="upgrade">
        <div><b>⬆️ Апгрейд</b><small>Улучшение до подарков Telegram</small></div>
        <span class="game-ico">🎁</span>
      </button>
      <button type="button" class="game-tile" data-open="cases">
        <div><b>📦 Кейсы</b><small>Обычный, редкий и легендарный</small></div>
        <span class="game-ico">💎</span>
      </button>
      <button type="button" class="game-tile" data-open="dice">
        <div><b>🎲 Кости</b><small>Дуэль 2 кубика · выплата 2.0x</small></div>
        <span class="game-ico">⚡</span>
      </button>
      <button type="button" class="game-tile" id="btn-start-runner">
        <div><b>🏂 3D Раннер</b><small>Зимняя трасса Three.js · личный рекорд</small></div>
        <span class="game-ico">❄️</span>
      </button>
    </section>

    <section class="pane" data-pane="earn">
      <div class="card">
        <div class="row">
          <b>🎁 Бонус дня</b>
          <button type="button" class="btn-accent" id="btn-daily">Забрать</button>
        </div>
        <small style="color:var(--sub)">Серия до 7 дней (на 7-й день — 21 ⭐).</small>
      </div>
      <div class="card">
        <div class="row">
          <b>🎡 Колесо фортуны</b>
          <button type="button" class="btn-accent" id="btn-wheel">Крутить</button>
        </div>
        <small id="wheel-result" style="color:var(--sub)">Бесплатный спин 1 раз в день по МСК.</small>
      </div>
      <div class="card">
        <div class="row">
          <b>📋 Задания дня</b>
          <button type="button" class="btn-sec" id="btn-quests-refresh">Обновить</button>
        </div>
        <div id="quests-list" class="list-box"></div>
      </div>
    </section>

    <section class="pane" data-pane="bonuses">
      <div class="card">
        <div class="row">
          <b>👑 Mishka Pass</b>
          <button type="button" class="btn-accent" id="btn-pass-buy">Royal · 150 ⭐</button>
        </div>
        <small id="pass-meta" style="color:var(--sub)">Загрузка сезона…</small>
        <button type="button" class="btn-sec" id="btn-pass-claim-all">Забрать все доступные награды</button>
        <div id="pass-list" class="list-box"></div>
      </div>
      <div class="card">
        <b>🤝 Реферальная программа</b>
        <small id="ref-stats" style="color:var(--sub)">Приглашено: 0 · Заработано: 0 ⭐</small>
        <input id="ref-link" class="field" type="text" readonly>
        <div class="grid2">
          <button type="button" class="btn-sec" id="btn-ref-copy">Копировать</button>
          <button type="button" class="btn-accent" id="btn-ref-share">Поделиться</button>
        </div>
      </div>
      <div class="card">
        <b>🎟 Промокод</b>
        <div class="row">
          <input id="promo-code" class="field" type="text" placeholder="ВВЕДИ КОД">
          <button type="button" class="btn-accent" id="btn-promo-apply">ОК</button>
        </div>
      </div>
    </section>

    <section class="pane" data-pane="profile">
      <div class="card">
        <div class="row">
          <div>
            <b id="prof-name" style="font-size:16px">Игрок</b>
            <div id="prof-meta" style="font-size:12px;color:var(--sub)">ID: — · Рекорд: 0</div>
          </div>
          <b id="prof-stars" style="color:var(--gold);font-size:15px">0 ⭐</b>
        </div>
        <div class="grid2">
          <button type="button" class="btn-accent" id="btn-prof-topup">Пополнить</button>
          <button type="button" class="btn-sec" id="btn-prof-wd">Вывод звёзд</button>
        </div>
      </div>
      <div class="card">
        <b>✨ Аватарка</b>
        <div id="avatar-chips" class="chips"></div>
      </div>
      <div class="card">
        <b>🛡 Режим стримера</b>
        <label class="switch-row"><span>Скрыть ник</span><input type="checkbox" id="sw-hide-nick"></label>
        <label class="switch-row"><span>Скрыть баланс</span><input type="checkbox" id="sw-hide-bal"></label>
      </div>
      <div class="grid2">
        <button type="button" class="btn-sec" data-open="inv">🎒 Инвентарь</button>
        <button type="button" class="btn-sec" data-open="gifts">🎁 Подарки TG</button>
        <button type="button" class="btn-sec" data-open="leaders">🏆 Лидеры</button>
        <button type="button" class="btn-sec" id="btn-open-admin" style="display:none">🔔 Заявки</button>
      </div>
    </section>
  </main>

  <nav id="tabbar">
    <button type="button" class="tab-btn act" data-tab="games"><span class="ic">🏠</span><span>Игры</span></button>
    <button type="button" class="tab-btn" data-tab="earn"><span class="ic">✅</span><span>Заработок</span></button>
    <button type="button" class="tab-btn tab-center" data-open="upgrade">Апгрейд</button>
    <button type="button" class="tab-btn" data-tab="bonuses"><span class="ic">⭐</span><span>Бонусы</span></button>
    <button type="button" class="tab-btn" data-tab="profile"><span class="ic">👤</span><span>Профиль</span></button>
  </nav>
</div>

<div id="ov-crash" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>🚀 Краш</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <div class="cr-wrap">
      <canvas id="cr-canvas" width="380" height="210"></canvas>
      <div id="cr-mult">1.00x</div>
      <div id="cr-status">Подключение…</div>
    </div>
    <div id="cr-hist" class="chips"></div>
    <div class="grid2">
      <button type="button" class="btn-accent" id="cr-slot-0">Слот 1: пусто</button>
      <button type="button" class="btn-sec" id="cr-slot-1">Слот 2: пусто</button>
    </div>
    <div class="grid2">
      <input id="cr-amt" class="field" type="number" min="1" max="500" value="10" placeholder="Ставка ⭐">
      <input id="cr-auto" class="field" type="number" step="0.1" min="1.1" max="24.99" value="2.0" placeholder="Авто x">
    </div>
    <button type="button" class="btn-accent" id="cr-action">Сделать ставку</button>
    <button type="button" class="btn-danger" id="cr-cancel" style="display:none">Отменить ставку</button>
    <div id="cr-bets" class="list-box"></div>
  </div>
</div>

<div id="ov-tower" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>🏰 Башня</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <div class="grid3">
      <input id="tw-amt" class="field" type="number" min="1" max="500" value="10">
      <button type="button" class="btn-accent" id="tw-start">Старт</button>
      <button type="button" class="btn-sec" id="tw-cash" disabled>Забрать</button>
    </div>
    <div id="tw-board" class="tw-grid"></div>
  </div>
</div>

<div id="ov-arena" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>🏟 Арена</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <div id="ar-info" class="card">Загрузка раунда…</div>
    <div class="grid3">
      <input id="ar-amt" class="field" type="number" min="10" max="500" value="10">
      <button type="button" class="btn-accent" id="ar-bet">Войти</button>
      <button type="button" class="btn-danger" id="ar-cancel">Отмена</button>
    </div>
    <div id="ar-players" class="list-box"></div>
  </div>
</div>

<div id="ov-upgrade" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>⬆️ Апгрейд</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <input id="upg-amt" class="field" type="number" min="1" max="100" value="10">
    <div id="upg-meta" class="card">Выбери подарок</div>
    <button type="button" class="btn-accent" id="upg-roll">Крутить апгрейд</button>
    <div id="upg-gifts" class="grid3"></div>
  </div>
</div>

<div id="ov-cases" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>📦 Кейсы</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <button type="button" class="game-tile" data-case="basic">
      <div><b>📦 Обычный · 25 ⭐</b><small>Открыть</small></div>
      <span class="game-ico">🎁</span>
    </button>
    <button type="button" class="game-tile" data-case="rare">
      <div><b>🎁 Редкий · 100 ⭐</b><small>Открыть</small></div>
      <span class="game-ico">💎</span>
    </button>
    <button type="button" class="game-tile" data-case="legend">
      <div><b>👑 Легендарный · 500 ⭐</b><small>Открыть</small></div>
      <span class="game-ico">👑</span>
    </button>
    <div id="case-out" class="card">Выбери кейс</div>
  </div>
</div>

<div id="ov-dice" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>🎲 Кости</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <input id="dice-amt" class="field" type="number" min="1" max="100" value="10">
    <button type="button" class="btn-accent" id="dice-roll">Бросить 2 кубика (2.0x)</button>
    <div id="dice-out" class="card">Сделай ставку и брось кубики</div>
  </div>
</div>

<div id="ov-inv" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>🎒 Инвентарь</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <div id="inv-list" class="list-box"></div>
  </div>
</div>

<div id="ov-gifts" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>🎁 Подарки Telegram</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <div id="gifts-list" class="list-box"></div>
  </div>
</div>

<div id="ov-leaders" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>🏆 Лидеры</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <div id="leaders-list" class="list-box"></div>
  </div>
</div>

<div id="ov-wallet" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2 id="wallet-title">⭐ Пополнение</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <input id="wallet-amt" class="field" type="number" min="1" max="1000" value="50">
    <button type="button" class="btn-accent" id="wallet-submit">Продолжить</button>
  </div>
</div>

<div id="ov-admin" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>🔔 Заявки</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <div id="admin-list" class="list-box"></div>
  </div>
</div>

<div id="runner-layer">
  <div id="runner-hud">
    <span id="rh-score" class="rh-pill">Счёт: 0</span>
    <button type="button" id="btn-runner-exit" class="rh-pill">Выйти</button>
  </div>
  <div id="runner-over">
    <div class="card" style="width:100%;max-width:320px;text-align:center">
      <b id="runner-final">Счёт: 0</b>
      <div class="grid2">
        <button type="button" class="btn-accent" id="btn-runner-retry">Ещё раз</button>
        <button type="button" class="btn-sec" id="btn-runner-menu">В меню</button>
      </div>
    </div>
  </div>
</div>

<div id="maint-overlay">
  <div class="card" style="width:100%;max-width:330px;text-align:center">
    <div style="font-size:40px">🛠️</div>
    <b>Бот обновляется</b>
    <div id="maint-msg" style="font-size:13px;color:var(--sub)">Идёт обновление бота — скоро вернёмся ✨</div>
    <button type="button" class="btn-accent" id="btn-maint-check">Проверить снова</button>
  </div>
</div>

<div id="toast"></div>

<script>
(function () {
  "use strict";

  var ADMIN_ID = "8834515141";
  var BOT_USERNAME = "MishkaRunGame_bot";
  var SLASH = "/";
  var TG_ORIGIN = "https:" + SLASH + SLASH + "t.me";
  var API = (location.protocol === "http:" || location.protocol === "https:")
    ? location.origin
    : "https:" + SLASH + SLASH + "amvera.tech";
  var tg = (window.Telegram && window.Telegram.WebApp) ? window.Telegram.WebApp : {
    initData: "",
    initDataUnsafe: {},
    expand: function () {},
    ready: function () {},
    disableVerticalSwipes: function () {},
    openTelegramLink: function (u) { window.open(u, "_blank"); },
    openInvoice: function () {}
  };
  try {
    tg.expand();
    tg.ready();
    if (typeof tg.disableVerticalSwipes === "function") tg.disableVerticalSwipes();
  } catch (e) {}

  var AVATARS = [
    ["snow", "❄️"], ["star", "⭐"], ["bear", "🐻"], ["gift", "🎁"], ["rocket", "🚀"],
    ["crown", "👑"], ["fire", "🔥"], ["gem", "💎"], ["santa", "🎅"], ["tree", "🎄"]
  ];
  var UPGRADE_GIFTS = [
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
  var TOWER_MULTS = [2.55, 7.65, 22.95, 68.85, 206.55, 619.65, 1858.95, 5576.85, 16730.55];

  var app = {
    stars: 0,
    best: 0,
    inv: [],
    avatar: "snow",
    hideNick: localStorage.getItem("hideNick") === "1",
    hideBal: localStorage.getItem("hideBal") === "1",
    activeOverlay: "",
    walletMode: "topup",
    crashSlot: 0,
    crashData: null,
    towerGame: null,
    selectedUpg: UPGRADE_GIFTS[0].id
  };

  function $(id) { return document.getElementById(id); }
  function myUser() { return (tg.initDataUnsafe && tg.initDataUnsafe.user) ? tg.initDataUnsafe.user : null; }
  function myUid() { var u = myUser(); return u ? String(u.id) : "0"; }
  function isAdmin() { return myUid() === ADMIN_ID; }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  var toastTimer = null;
  function toast(msg, isErr) {
    var el = $("toast");
    el.textContent = String(msg || "");
    el.className = isErr ? "err" : "";
    el.style.display = "block";
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.style.display = "none"; }, isErr ? 3200 : 2200);
  }

  async function apiGet(path) {
    var ctrl = new AbortController();
    var timer = setTimeout(function () { ctrl.abort(); }, 6000);
    try {
      var res = await fetch(API + path, { signal: ctrl.signal });
      return await res.json();
    } catch (e) {
      return null;
    } finally {
      clearTimeout(timer);
    }
  }

  async function apiPost(path, payload) {
    var ctrl = new AbortController();
    var timer = setTimeout(function () { ctrl.abort(); }, 6000);
    try {
      var body = Object.assign({ initData: tg.initData || "" }, payload || {});
      var res = await fetch(API + path, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
        signal: ctrl.signal
      });
      return await res.json();
    } catch (e) {
      return null;
    } finally {
      clearTimeout(timer);
    }
  }

  function avatarEmoji(id) {
    for (var i = 0; i < AVATARS.length; i++) {
      if (AVATARS[i][0] === id) return AVATARS[i][1];
    }
    return "❄️";
  }

  function giftMeta(gid) {
    var s = String(gid || "");
    for (var i = 0; i < UPGRADE_GIFTS.length; i++) {
      if (UPGRADE_GIFTS[i].id === s) return UPGRADE_GIFTS[i];
    }
    return { id: s, name: "Подарок " + s, emoji: "🎁", price: 15 };
  }

  function renderHud() {
    var u = myUser();
    var balText = app.hideBal ? "•••" : String(Math.floor(app.stars || 0));
    $("top-stars").textContent = balText;
    $("prof-stars").textContent = balText + " ⭐";
    $("btn-top-ava").textContent = avatarEmoji(app.avatar);
    $("prof-name").textContent = app.hideNick ? "Стример" : ((u && u.first_name) || "Игрок");
    $("prof-meta").textContent = "ID: " + myUid() + " · Рекорд: " + Math.floor(app.best || 0);
    $("sw-hide-nick").checked = app.hideNick;
    $("sw-hide-bal").checked = app.hideBal;
    $("btn-open-admin").style.display = isAdmin() ? "block" : "none";
    $("ref-link").value = TG_ORIGIN + SLASH + BOT_USERNAME + "?start=" + myUid();
  }

  async function syncProfile(extra) {
    if (!tg.initData) {
      renderHud();
      return;
    }
    var payload = Object.assign({
      best: app.best,
      avatar: app.avatar,
      hideNick: app.hideNick,
      hideBal: app.hideBal
    }, extra || {});
    var r = await apiPost("/api/sync", payload);
    if (r && r.ok && r.you) {
      app.stars = Number(r.you.stars || 0);
      app.best = Math.max(app.best, Number(r.you.best || 0));
      app.inv = Array.isArray(r.you.inv) ? r.you.inv : [];
      if (r.you.avatar) app.avatar = r.you.avatar;
      renderHud();
    }
  }

  async function checkMaintenance() {
    var d = await apiGet("/api/maintenance?t=" + Date.now());
    var blocked = !!(d && d.ok && d.active && !isAdmin());
    $("maint-msg").textContent = (d && d.message) ? d.message : "Идёт обновление бота — скоро вернёмся ✨";
    $("maint-overlay").classList.toggle("open", blocked);
  }

  async function loadLiveWins() {
    var r = await apiGet("/api/live_wins");
    var box = $("live-list");
    if (!r || !r.ok || !Array.isArray(r.items) || !r.items.length) {
      box.innerHTML = '<span class="live-chip">Ожидаем выигрыши…</span>';
      return;
    }
    box.innerHTML = r.items.slice(-12).reverse().map(function (it) {
      return '<span class="live-chip">' + esc(it.icon || "⭐") + " " + esc(it.who || "Игрок") + " " + esc(it.label || "") + "</span>";
    }).join("");
  }

  function switchTab(name) {
    document.querySelectorAll("#scroll-body .pane").forEach(function (el) {
      el.classList.toggle("act", el.getAttribute("data-pane") === name);
    });
    document.querySelectorAll("#tabbar .tab-btn[data-tab]").forEach(function (el) {
      el.classList.toggle("act", el.getAttribute("data-tab") === name);
    });
    if (name === "earn") loadQuests();
    if (name === "bonuses") { loadPass(); loadRef(); }
  }

  function openOverlay(name) {
    closeAllOverlays();
    app.activeOverlay = name;
    var el = $("ov-" + name);
    if (el) el.classList.add("open");
    if (name === "crash") pollCrash();
    if (name === "tower") loadTowerState();
    if (name === "arena") pollArena();
    if (name === "upgrade") renderUpgrade();
    if (name === "inv") renderInv();
    if (name === "gifts") loadGifts();
    if (name === "leaders") loadLeaders();
    if (name === "admin") loadAdmin();
  }

  function closeAllOverlays() {
    app.activeOverlay = "";
    document.querySelectorAll(".overlay.open").forEach(function (el) {
      el.classList.remove("open");
    });
  }

  async function loadQuests() {
    var r = await apiPost("/api/quests");
    var box = $("quests-list");
    if (!r || !r.ok) {
      box.innerHTML = '<div class="list-row">Не удалось загрузить задания</div>';
      return;
    }
    if (r.stars != null) { app.stars = r.stars; renderHud(); }
    box.innerHTML = (r.qs || []).map(function (q) {
      return '<div class="list-row"><span>' + esc(q.txt) + " (" + q.prog + SLASH + q.goal + ")</span><b>" +
        (q.done ? "✓ " : "") + "+" + q.rew + " ⭐</b></div>";
    }).join("") + '<div class="list-row"><span>Бонус за все 3 задания</span><b>' +
      (r.bonus ? "✓ " : "") + "+3 ⭐</b></div>";
  }

  async function loadPass() {
    var r = await apiPost("/api/pass/state");
    if (!r || !r.ok) return;
    $("pass-meta").textContent = "Сезон " + r.week + " · Уровень " + r.curLvl + SLASH + "15 · " + r.xp + SLASH + r.maxXp + " XP";
    $("btn-pass-buy").textContent = r.royal ? "Royal активен" : ("Royal · " + r.price + " ⭐");
    $("btn-pass-buy").disabled = !!r.royal;
    $("pass-list").innerHTML = (r.levels || []).map(function (lv) {
      var freeDone = (r.claimFree || []).indexOf(lv.lvl) >= 0;
      var royalDone = (r.claimRoyal || []).indexOf(lv.lvl) >= 0;
      return '<div class="list-row"><span>Ур. ' + lv.lvl + " (" + lv.reqXp + " XP)</span><span>" +
        esc(lv.free.label) + (freeDone ? " ✓" : "") + " · 👑 " + esc(lv.royal.label) + (royalDone ? " ✓" : "") + "</span></div>";
    }).join("");
  }

  async function loadRef() {
    var r = await apiPost("/api/ref/info");
    if (!r || !r.ok) return;
    $("ref-stats").textContent = "Приглашено: " + r.count + " · Заработано: " + r.earned + " ⭐";
    if (r.link) $("ref-link").value = r.link;
  }

  function renderAvatars() {
    $("avatar-chips").innerHTML = AVATARS.map(function (pair) {
      return '<button type="button" class="chip' + (app.avatar === pair[0] ? " act" : "") + '" data-ava="' + pair[0] + '">' + pair[1] + "</button>";
    }).join("");
  }

  function renderUpgrade() {
    var amt = Math.max(1, Math.min(100, parseInt($("upg-amt").value, 10) || 10));
    $("upg-gifts").innerHTML = UPGRADE_GIFTS.map(function (g) {
      var sel = g.id === app.selectedUpg ? " act" : "";
      return '<button type="button" class="chip' + sel + '" style="height:auto;padding:8px 4px;border-radius:12px" data-upg="' + g.id + '">' +
        g.emoji + "<br>" + esc(g.name) + "<br>" + g.price + " ⭐</button>";
    }).join("");
    var g = giftMeta(app.selectedUpg);
    var chance = Math.min(95, Math.max(1, (amt / g.price) * 92));
    $("upg-meta").textContent = "Цель: " + g.emoji + " " + g.name + " · Шанс: " + chance.toFixed(1) + "%";
  }

  function renderInv() {
    var box = $("inv-list");
    if (!app.inv.length) {
      box.innerHTML = '<div class="list-row">Инвентарь пуст</div>';
      return;
    }
    box.innerHTML = app.inv.map(function (gid) {
      var g = giftMeta(gid);
      return '<div class="list-row"><span>' + g.emoji + " " + esc(g.name) + " (" + g.price + ' ⭐)</span>' +
        '<span class="chips">' +
        '<button type="button" class="chip act" data-sell="' + esc(gid) + '">Продать</button>' +
        '<button type="button" class="chip" data-wdgift="' + esc(gid) + '">Вывести</button>' +
        "</span></div>";
    }).join("");
  }

  async function loadGifts() {
    var box = $("gifts-list");
    box.innerHTML = '<div class="list-row">Загрузка каталога…</div>';
    var r = await apiPost("/api/gifts");
    if (!r || !r.ok || !Array.isArray(r.gifts)) {
      box.innerHTML = '<div class="list-row">Каталог временно недоступен</div>';
      return;
    }
    box.innerHTML = r.gifts.map(function (g) {
      return '<div class="list-row"><span>' + esc(g.name || ("Подарок " + g.id)) + " · " + g.price + ' ⭐</span>' +
        '<button type="button" class="chip act" data-buygift="' + esc(g.id) + '">Купить</button></div>';
    }).join("");
  }

  async function loadLeaders() {
    var box = $("leaders-list");
    box.innerHTML = '<div class="list-row">Загрузка…</div>';
    var r = await apiGet("/api/leaderboard");
    if (!r || !r.ok || !Array.isArray(r.top)) {
      box.innerHTML = '<div class="list-row">Ошибка загрузки</div>';
      return;
    }
    box.innerHTML = r.top.map(function (p, i) {
      var bal = p.wallet == null ? "•••" : p.wallet;
      return '<div class="list-row"><span>#' + (i + 1) + " " + avatarEmoji(p.avatar) + " " + esc(p.name) +
        "</span><b>" + p.best + " · " + bal + " ⭐</b></div>";
    }).join("");
  }

  async function loadAdmin() {
    if (!isAdmin()) return;
    var r = await apiGet("/api/requests");
    var box = $("admin-list");
    if (!r || !r.ok || !Array.isArray(r.list) || !r.list.length) {
      box.innerHTML = '<div class="list-row">Активных заявок нет</div>';
      return;
    }
    box.innerHTML = r.list.map(function (req) {
      var label = req.type === "stars" ? (req.n + " ⭐") : (req.gift || "Подарок");
      return '<div class="list-row"><span>' + esc(req.name) + " · " + esc(label) + "</span>" +
        '<span class="chips">' +
        '<button type="button" class="chip act" data-req-ok="' + esc(req.id) + '">✓</button>' +
        '<button type="button" class="chip" data-req-no="' + esc(req.id) + '">✕</button>' +
        "</span></div>";
    }).join("");
  }

  function drawCrashCanvas(mult, phase) {
    var cv = $("cr-canvas");
    var ctx = cv.getContext("2d");
    var w = cv.width;
    var h = cv.height;
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = "#060c1a";
    ctx.fillRect(0, 0, w, h);
    var p = phase === "fly" ? Math.min(1, Math.log(Math.max(1, mult)) / Math.log(25)) : 0;
    var ex = 24 + (w - 48) * p;
    var ey = h - 22 - (h - 54) * Math.pow(p, 0.78);
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.moveTo(24, h - 22);
    ctx.quadraticCurveTo(24 + (ex - 24) * 0.6, h - 22, ex, ey);
    ctx.stroke();
    ctx.fillStyle = "#fde047";
    ctx.beginPath();
    ctx.arc(ex, ey, 6, 0, Math.PI * 2);
    ctx.fill();
  }

  async function pollCrash() {
    var r = await apiPost("/api/crash/state");
    if (!r || !r.ok) return;
    app.crashData = r;
    if (r.wallet != null) { app.stars = r.wallet; renderHud(); }
    $("cr-mult").textContent = Number(r.mult || 1).toFixed(2) + "x";
    $("cr-status").textContent = r.phase === "bet"
      ? ("Ставки: " + Math.ceil((r.left || 0) / 1000) + " с")
      : "Полёт ракеты";
    drawCrashCanvas(Number(r.mult || 1), r.phase);
    $("cr-hist").innerHTML = (r.hist || []).slice(0, 12).map(function (x) {
      return '<span class="chip">' + Number(x).toFixed(2) + "x</span>";
    }).join("");

    var slots = Array.isArray(r.mySlots) ? r.mySlots : [r.me || null, null];
    $("cr-slot-0").className = app.crashSlot === 0 ? "btn-accent" : "btn-sec";
    $("cr-slot-1").className = app.crashSlot === 1 ? "btn-accent" : "btn-sec";
    $("cr-slot-0").textContent = slots[0] ? ("Слот 1: " + slots[0].amt + " ⭐") : "Слот 1: пусто";
    $("cr-slot-1").textContent = slots[1] ? ("Слот 2: " + slots[1].amt + " ⭐") : "Слот 2: пусто";

    var cur = slots[app.crashSlot];
    var actBtn = $("cr-action");
    var cancelBtn = $("cr-cancel");
    if (r.phase === "bet") {
      actBtn.textContent = cur ? "Ставка принята" : "Сделать ставку";
      actBtn.disabled = !!cur;
      cancelBtn.style.display = (cur && !cur.cash) ? "block" : "none";
    } else {
      cancelBtn.style.display = "none";
      if (cur && !cur.cash) {
        actBtn.disabled = false;
        actBtn.textContent = "Забрать " + Number(r.mult || 1).toFixed(2) + "x";
      } else {
        actBtn.disabled = true;
        actBtn.textContent = cur && cur.cash ? ("Забрано " + Number(cur.mult).toFixed(2) + "x") : "Ожидание раунда";
      }
    }

    $("cr-bets").innerHTML = (r.bets || []).map(function (b) {
      return '<div class="list-row"><span>' + esc(b.name) + " · " + b.amt + " ⭐</span><b>" +
        (b.cash ? ("✓ " + Number(b.mult).toFixed(2) + "x") : "в игре") + "</b></div>";
    }).join("");
  }

  function renderTower(boomDoor, safeDoor, boomFloor) {
    var g = app.towerGame;
    var curFloor = g ? Number(g.floor || 0) : -1;
    var rows = [];
    for (var f = 0; f < 9; f++) {
      var btns = "";
      for (var d = 0; d < 3; d++) {
        var cls = "tw-door";
        var lbl = "🚪";
        var dis = !(g && f === curFloor);
        if (g && f < curFloor && g.path && g.path[f] === d) { cls += " ok"; lbl = "✓"; }
        if (boomFloor === f) {
          if (d === boomDoor) { cls += " boom"; lbl = "💣"; }
          else if (d === safeDoor) { cls += " ok"; lbl = "✓"; }
        }
        if (g && f === curFloor) cls += " cur";
        btns += '<button type="button" class="' + cls + '" data-door="' + d + '"' + (dis ? " disabled" : "") + ">" + lbl + "</button>";
      }
      rows.push('<div class="tw-row"><span>' + (f + 1) + "</span>" + btns + "</div>");
    }
    $("tw-board").innerHTML = rows.join("");
    $("tw-cash").disabled = !(g && curFloor > 0);
    $("tw-cash").textContent = (g && curFloor > 0)
      ? ("Забрать " + Math.floor(g.bet * TOWER_MULTS[curFloor - 1]) + " ⭐")
      : "Забрать";
  }

  async function loadTowerState() {
    var r = await apiPost("/api/tower/state");
    app.towerGame = (r && r.ok && r.game) ? r.game : null;
    renderTower(-1, -1, -1);
  }

  async function pollArena() {
    var r = await apiPost("/api/arena/state");
    if (!r || !r.ok) return;
    if (r.stars != null) { app.stars = r.stars; renderHud(); }
    var rnd = r.round;
    if (!rnd) {
      $("ar-info").textContent = "Ожидание первой ставки (10–500 ⭐).";
      $("ar-players").innerHTML = "";
      return;
    }
    $("ar-info").textContent = "Раунд #" + rnd.id + " · Банк: " + rnd.total + " ⭐ · " +
      (rnd.phase === "countdown"
        ? (rnd.left == null ? "Ждём 2-го игрока" : ("До старта: " + rnd.left + " с"))
        : "Завершён");
    $("ar-players").innerHTML = (rnd.players || []).map(function (p) {
      return '<div class="list-row"><span>' + esc(p.name) + " · " + p.stake + " ⭐</span><b>" +
        p.chance + "%</b></div>";
    }).join("");
  }

  var runner = {
    active: false, raf: 0, lane: 1, x: 0, y: 0, vy: 0, score: 0,
    scene: null, cam: null, ren: null, bear: null, obs: []
  };

  function loadThree() {
    if (window.THREE) return Promise.resolve(window.THREE);
    return new Promise(function (resolve) {
      var s = document.createElement("script");
      s.src = ["https:", "", "cdn.jsdelivr.net", "npm", "three@0.149.0", "build", "three.min.js"].join(SLASH);
      s.onload = function () { resolve(window.THREE || null); };
      s.onerror = function () { resolve(null); };
      document.head.appendChild(s);
    });
  }

  async function startRunner() {
    var T = await loadThree();
    if (!T) { toast("Не удалось загрузить Three.js", true); return; }
    var layer = $("runner-layer");
    layer.classList.add("open");
    $("runner-over").classList.remove("open");
    if (!runner.ren) {
      runner.ren = new T.WebGLRenderer({ antialias: true });
      runner.ren.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
      layer.insertBefore(runner.ren.domElement, layer.firstChild);
      runner.scene = new T.Scene();
      runner.scene.background = new T.Color(0x9fd4ff);
      runner.cam = new T.PerspectiveCamera(62, window.innerWidth / window.innerHeight, 0.1, 140);
      runner.cam.position.set(0, 3.2, 6.2);
      runner.cam.lookAt(0, 0.8, -8);
      runner.scene.add(new T.HemisphereLight(0xffffff, 0x7a9cc6, 1.2));
      var ground = new T.Mesh(
        new T.PlaneGeometry(18, 180),
        new T.MeshStandardMaterial({ color: 0xf4f9ff })
      );
      ground.rotation.x = -Math.PI / 2;
      ground.position.z = -70;
      runner.scene.add(ground);
      runner.bear = new T.Mesh(
        new T.BoxGeometry(0.9, 1.2, 0.8),
        new T.MeshStandardMaterial({ color: 0x8b5a2b })
      );
      runner.scene.add(runner.bear);
    }
    runner.ren.setSize(window.innerWidth, window.innerHeight);
    runner.obs.forEach(function (o) { runner.scene.remove(o.mesh); });
    runner.obs = [];
    runner.lane = 1;
    runner.x = 0;
    runner.y = 0;
    runner.vy = 0;
    runner.score = 0;
    runner.active = true;

    var lanes = [-2.2, 0, 2.2];
    function loop() {
      if (!runner.active) return;
      runner.score += 0.25;
      runner.vy -= 0.015;
      runner.y = Math.max(0, runner.y + runner.vy);
      if (runner.y === 0) runner.vy = 0;
      runner.x += (lanes[runner.lane] - runner.x) * 0.22;
      runner.bear.position.set(runner.x, 0.6 + runner.y, 0);
      if (Math.random() < 0.03) {
        var ln = Math.floor(Math.random() * 3);
        var mesh = new T.Mesh(
          new T.ConeGeometry(0.55, 1.3, 8),
          new T.MeshStandardMaterial({ color: 0x166534 })
        );
        mesh.position.set(lanes[ln], 0.65, -75);
        runner.scene.add(mesh);
        runner.obs.push({ mesh: mesh, lane: ln });
      }
      for (var i = runner.obs.length - 1; i >= 0; i--) {
        var o = runner.obs[i];
        o.mesh.position.z += 0.72;
        if (Math.abs(o.mesh.position.z) < 0.7 && o.lane === runner.lane && runner.y < 0.85) {
          runner.active = false;
          var finalScore = Math.floor(runner.score);
          app.best = Math.max(app.best, finalScore);
          $("runner-final").textContent = "Счёт: " + finalScore + " · Рекорд: " + app.best;
          $("runner-over").classList.add("open");
          syncProfile({ runDone: 1 });
          return;
        }
        if (o.mesh.position.z > 8) {
          runner.scene.remove(o.mesh);
          runner.obs.splice(i, 1);
        }
      }
      $("rh-score").textContent = "Счёт: " + Math.floor(runner.score);
      runner.ren.render(runner.scene, runner.cam);
      runner.raf = requestAnimationFrame(loop);
    }
    runner.raf = requestAnimationFrame(loop);
  }

  function stopRunner() {
    runner.active = false;
    cancelAnimationFrame(runner.raf);
    $("runner-layer").classList.remove("open");
    $("runner-over").classList.remove("open");
  }

  var touchStartX = null;
  $("runner-layer").addEventListener("touchstart", function (e) {
    if (e.touches && e.touches[0]) touchStartX = e.touches[0].clientX;
  }, { passive: true });
  $("runner-layer").addEventListener("touchend", function (e) {
    if (!runner.active || touchStartX == null) return;
    var endX = (e.changedTouches && e.changedTouches[0]) ? e.changedTouches[0].clientX : touchStartX;
    var dx = endX - touchStartX;
    touchStartX = null;
    if (Math.abs(dx) > 28) {
      runner.lane = Math.max(0, Math.min(2, runner.lane + (dx > 0 ? 1 : -1)));
    } else if (runner.y === 0) {
      runner.vy = 0.25;
    }
  }, { passive: true });

  document.addEventListener("keydown", function (e) {
    if (!runner.active) return;
    if (e.key === "ArrowLeft") runner.lane = Math.max(0, runner.lane - 1);
    if (e.key === "ArrowRight") runner.lane = Math.min(2, runner.lane + 1);
    if ((e.key === "ArrowUp" || e.key === " ") && runner.y === 0) runner.vy = 0.25;
  });

  document.querySelectorAll("#tabbar .tab-btn[data-tab]").forEach(function (btn) {
    btn.addEventListener("click", function () { switchTab(btn.getAttribute("data-tab")); });
  });
  document.querySelectorAll("[data-open]").forEach(function (btn) {
    btn.addEventListener("click", function () { openOverlay(btn.getAttribute("data-open")); });
  });
  document.querySelectorAll("[data-close]").forEach(function (btn) {
    btn.addEventListener("click", closeAllOverlays);
  });

  $("btn-top-ava").addEventListener("click", function () { switchTab("profile"); });
  $("btn-top-topup").addEventListener("click", function () {
    app.walletMode = "topup";
    $("wallet-title").textContent = "⭐ Пополнение (1–500)";
    $("wallet-amt").value = "50";
    openOverlay("wallet");
  });
  $("btn-prof-topup").addEventListener("click", function () {
    app.walletMode = "topup";
    $("wallet-title").textContent = "⭐ Пополнение (1–500)";
    $("wallet-amt").value = "50";
    openOverlay("wallet");
  });
  $("btn-prof-wd").addEventListener("click", function () {
    app.walletMode = "withdraw";
    $("wallet-title").textContent = "💸 Вывод звёзд (50–1000)";
    $("wallet-amt").value = "50";
    openOverlay("wallet");
  });
  $("wallet-submit").addEventListener("click", async function () {
    var amt = parseInt($("wallet-amt").value, 10) || 0;
    if (app.walletMode === "topup") {
      var r = await apiPost("/api/topup", { stars: amt });
      if (r && r.ok && r.invoice) {
        tg.openInvoice(r.invoice);
        toast("Счёт открыт");
      } else {
        toast("Сумма пополнения: 1–500 ⭐", true);
      }
    } else {
      var w = await apiPost("/api/request", { req: { type: "stars", n: amt } });
      if (w && w.ok) {
        await syncProfile();
        closeAllOverlays();
        toast("Заявка на вывод отправлена");
      } else {
        toast("Проверь баланс и лимит 50–1000 ⭐", true);
      }
    }
  });

  $("btn-daily").addEventListener("click", async function () {
    var r = await apiPost("/api/bonus/daily");
    if (r && r.ok) {
      app.stars = r.stars;
      renderHud();
      toast("+" + r.reward + " ⭐ (серия " + r.streak + SLASH + "7)");
    } else {
      toast("Бонус уже получен сегодня", true);
    }
  });
  $("btn-wheel").addEventListener("click", async function () {
    var r = await apiPost("/api/bonus/wheel");
    if (r && r.ok) {
      app.stars = r.stars;
      renderHud();
      $("wheel-result").textContent = "Выпало: +" + r.reward + " ⭐";
      toast("Колесо: +" + r.reward + " ⭐");
    } else {
      toast("Спин уже использован сегодня", true);
    }
  });
  $("btn-quests-refresh").addEventListener("click", loadQuests);
  $("btn-pass-buy").addEventListener("click", async function () {
    var r = await apiPost("/api/pass/buy");
    if (r && r.ok && r.invoice) tg.openInvoice(r.invoice);
    else toast("Не удалось создать счёт", true);
  });
  $("btn-pass-claim-all").addEventListener("click", async function () {
    var r = await apiPost("/api/pass/claim_all");
    if (r && r.ok) {
      app.stars = r.stars;
      renderHud();
      loadPass();
      toast("Забрано наград: " + r.count);
    } else {
      toast("Нет доступных наград", true);
    }
  });
  $("btn-ref-copy").addEventListener("click", function () {
    var link = $("ref-link").value;
    if (navigator.clipboard) navigator.clipboard.writeText(link).catch(function () {});
    toast("Ссылка скопирована");
  });
  $("btn-ref-share").addEventListener("click", function () {
    var shareUrl = TG_ORIGIN + SLASH + "share" + SLASH + "url?url=" + encodeURIComponent($("ref-link").value);
    tg.openTelegramLink(shareUrl);
  });
  $("btn-promo-apply").addEventListener("click", async function () {
    var code = $("promo-code").value.trim().toUpperCase();
    var r = await apiPost("/api/promo", { code: code });
    if (r && r.ok) {
      $("promo-code").value = "";
      await syncProfile();
      toast("Промокод: +" + r.reward + " ⭐");
    } else {
      toast("Промокод не подошёл", true);
    }
  });

  $("avatar-chips").addEventListener("click", function (e) {
    var b = e.target && e.target.closest ? e.target.closest("[data-ava]") : null;
    if (!b) return;
    app.avatar = b.getAttribute("data-ava");
    renderAvatars();
    syncProfile();
  });
  $("sw-hide-nick").addEventListener("change", function (e) {
    app.hideNick = !!e.target.checked;
    localStorage.setItem("hideNick", app.hideNick ? "1" : "0");
    syncProfile();
  });
  $("sw-hide-bal").addEventListener("change", function (e) {
    app.hideBal = !!e.target.checked;
    localStorage.setItem("hideBal", app.hideBal ? "1" : "0");
    syncProfile();
  });
  $("btn-open-admin").addEventListener("click", function () { openOverlay("admin"); });

  $("cr-slot-0").addEventListener("click", function () { app.crashSlot = 0; pollCrash(); });
  $("cr-slot-1").addEventListener("click", function () { app.crashSlot = 1; pollCrash(); });
  $("cr-action").addEventListener("click", async function () {
    var d = app.crashData;
    if (!d) return;
    if (d.phase === "bet") {
      var amt = parseInt($("cr-amt").value, 10) || 10;
      var autoVal = parseFloat($("cr-auto").value);
      var r = await apiPost("/api/crash/bet", {
        slot: app.crashSlot,
        amount: amt,
        auto: isFinite(autoVal) && autoVal >= 1.1 ? autoVal : null
      });
      if (r && r.ok) { app.stars = r.stars; renderHud(); pollCrash(); toast("Ставка принята"); }
      else toast("Не удалось поставить", true);
    } else if (d.phase === "fly") {
      var c = await apiPost("/api/crash/cashout", { slot: app.crashSlot, idx: d.idx });
      if (c && c.ok) { app.stars = c.stars; renderHud(); pollCrash(); toast("Забрано: +" + c.win + " ⭐"); }
      else toast("Раунд уже завершён", true);
    }
  });
  $("cr-cancel").addEventListener("click", async function () {
    var r = await apiPost("/api/crash/cancel", { slot: app.crashSlot });
    if (r && r.ok) { app.stars = r.stars; renderHud(); pollCrash(); toast("Ставка отменена"); }
  });

  $("tw-start").addEventListener("click", async function () {
    var bet = parseInt($("tw-amt").value, 10) || 10;
    var r = await apiPost("/api/tower/start", { bet: bet });
    if (r && r.ok) {
      app.stars = r.stars;
      app.towerGame = { bet: bet, floor: 0, path: [], hash: r.game.hash };
      renderHud();
      renderTower(-1, -1, -1);
    } else {
      toast("Не удалось начать башню", true);
    }
  });
  $("tw-cash").addEventListener("click", async function () {
    var r = await apiPost("/api/tower/cashout");
    if (r && r.ok) {
      app.stars = r.stars;
      app.towerGame = null;
      renderHud();
      renderTower(-1, -1, -1);
      toast("Башня: +" + r.win + " ⭐");
    }
  });
  $("tw-board").addEventListener("click", async function (e) {
    var btn = e.target && e.target.closest ? e.target.closest("[data-door]") : null;
    if (!btn || btn.disabled || !app.towerGame) return;
    var door = parseInt(btn.getAttribute("data-door"), 10);
    var r = await apiPost("/api/tower/pick", { door: door });
    if (!r || !r.ok) return;
    if (r.boom) {
      var bf = r.floor;
      app.towerGame = null;
      renderTower(door, r.safe, bf);
      toast("Ловушка!", true);
    } else if (r.top) {
      app.stars = r.stars;
      app.towerGame = null;
      renderHud();
      renderTower(-1, -1, -1);
      toast("Джекпот башни: +" + r.win + " ⭐");
    } else {
      app.towerGame.floor = r.floor;
      app.towerGame.path.push(door);
      renderTower(-1, -1, -1);
    }
  });

  $("ar-bet").addEventListener("click", async function () {
    var stake = parseInt($("ar-amt").value, 10) || 10;
    var r = await apiPost("/api/arena/bet", { stake: stake });
    if (r && r.ok) { app.stars = r.stars; renderHud(); pollArena(); toast("Ставка на арене принята"); }
    else toast("Не удалось войти в раунд", true);
  });
  $("ar-cancel").addEventListener("click", async function () {
    var r = await apiPost("/api/arena/cancel");
    if (r && r.ok) { await syncProfile(); pollArena(); toast("Ставка отменена"); }
  });

  $("upg-amt").addEventListener("input", renderUpgrade);
  $("upg-gifts").addEventListener("click", function (e) {
    var b = e.target && e.target.closest ? e.target.closest("[data-upg]") : null;
    if (!b) return;
    app.selectedUpg = b.getAttribute("data-upg");
    renderUpgrade();
  });
  $("upg-roll").addEventListener("click", async function () {
    var stake = parseInt($("upg-amt").value, 10) || 10;
    var r = await apiPost("/api/upgrade/roll", { stake: stake, gift_id: app.selectedUpg });
    if (!r || !r.ok) { toast("Не хватает звёзд или неверная ставка", true); return; }
    app.stars = r.stars;
    if (r.win && r.gift) {
      app.inv.push(String(r.gift.id));
      toast("Выигран подарок: " + r.gift.name);
    } else {
      toast("Не повезло", true);
    }
    renderHud();
  });

  document.querySelectorAll("[data-case]").forEach(function (btn) {
    btn.addEventListener("click", async function () {
      var r = await apiPost("/api/case/open", { tier: btn.getAttribute("data-case") });
      if (!r || !r.ok) { toast("Не хватает звёзд", true); return; }
      app.stars = r.stars;
      renderHud();
      $("case-out").textContent = r.win > 0 ? ("Выигрыш: +" + r.win + " ⭐") : "Пусто";
    });
  });

  $("dice-roll").addEventListener("click", async function () {
    var bet = parseInt($("dice-amt").value, 10) || 10;
    var r = await apiPost("/api/dice", { bet: bet });
    if (!r || !r.ok) { toast("Не хватает звёзд или слишком быстро", true); return; }
    app.stars = r.stars;
    renderHud();
    $("dice-out").textContent = "Ты: " + r.you + " · Соперник: " + r.bot + " → " +
      (r.result === "win" ? ("+" + r.win + " ⭐") : ("−" + bet + " ⭐"));
  });

  $("inv-list").addEventListener("click", async function (e) {
    var sBtn = e.target && e.target.closest ? e.target.closest("[data-sell]") : null;
    if (sBtn) {
      var r = await apiPost("/api/inv/sell", { gift_id: sBtn.getAttribute("data-sell") });
      if (r && r.ok) {
        app.stars = r.stars;
        app.inv = r.inv || [];
        renderHud();
        renderInv();
        toast("Продано за +" + r.sold + " ⭐");
      }
      return;
    }
    var wBtn = e.target && e.target.closest ? e.target.closest("[data-wdgift]") : null;
    if (wBtn) {
      var gid = wBtn.getAttribute("data-wdgift");
      var gm = giftMeta(gid);
      var w = await apiPost("/api/request", { req: { type: "gift", id: gid, gift: gm.name, stars: gm.price } });
      if (w && w.ok) {
        await syncProfile();
        renderInv();
        toast("Заявка на вывод подарка отправлена");
      }
    }
  });

  $("gifts-list").addEventListener("click", async function (e) {
    var b = e.target && e.target.closest ? e.target.closest("[data-buygift]") : null;
    if (!b) return;
    var r = await apiPost("/api/buygift", { gift: "tg_" + b.getAttribute("data-buygift") });
    if (r && r.ok) {
      app.stars = r.stars;
      renderHud();
      toast(r.sent ? "Подарок отправлен в Telegram" : "Заявка создана");
    } else {
      toast("Не хватает звёзд", true);
    }
  });

  $("admin-list").addEventListener("click", async function (e) {
    var okBtn = e.target && e.target.closest ? e.target.closest("[data-req-ok]") : null;
    if (okBtn) {
      await apiPost("/api/requests/done", { id: okBtn.getAttribute("data-req-ok"), cancel: false });
      loadAdmin();
      return;
    }
    var noBtn = e.target && e.target.closest ? e.target.closest("[data-req-no]") : null;
    if (noBtn) {
      await apiPost("/api/requests/done", { id: noBtn.getAttribute("data-req-no"), cancel: true });
      loadAdmin();
    }
  });

  $("btn-start-runner").addEventListener("click", startRunner);
  $("btn-runner-exit").addEventListener("click", stopRunner);
  $("btn-runner-menu").addEventListener("click", stopRunner);
  $("btn-runner-retry").addEventListener("click", startRunner);
  $("btn-maint-check").addEventListener("click", checkMaintenance);

  renderAvatars();
  renderHud();
  checkMaintenance();
  syncProfile();
  loadLiveWins();

  setInterval(function () {
    if (document.hidden) return;
    if (app.activeOverlay === "crash") pollCrash();
    if (app.activeOverlay === "arena") pollArena();
  }, 500);

  setInterval(function () {
    if (document.hidden) return;
    checkMaintenance();
    loadLiveWins();
  }, 5000);
})();
</script>
</body>
</html>
"""


def verify_html(html_text: str) -> None:
    blocks = re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", html_text, flags=re.IGNORECASE)
    if len(blocks) != 1:
        raise RuntimeError(f"Ожидался ровно 1 <script>-блок, найдено: {len(blocks)}")

    for pat in FORBIDDEN_PATTERNS:
        if re.search(pat, html_text):
            raise RuntimeError(f"Обнаружен запрещённый перехват: {pat}")

    node = shutil.which("node")
    if node:
        with tempfile.TemporaryDirectory() as tmp:
            js_file = Path(tmp) / "app.js"
            js_file.write_text(blocks[0], encoding="utf-8")
            res = subprocess.run([node, "--check", str(js_file)], capture_output=True, text=True, check=False)
            if res.returncode != 0:
                raise RuntimeError(f"Ошибка синтаксиса JS: {res.stderr.strip()}")
    print(f"index.html проверен: {len(blocks)} скрипт, запрещённых перехватов нет")


def clean_html(path: Path) -> None:
    verify_html(CLEAN_INDEX_HTML)
    before = path.stat().st_size if path.is_file() else 0
    path.write_text(CLEAN_INDEX_HTML, encoding="utf-8")
    print(f"index.html пересобран начисто: {before} -> {len(CLEAN_INDEX_HTML.encode('utf-8'))} байт")


def patch_bot(path: Path) -> None:
    if not path.is_file():
        return
    src = path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")

    nested_dedup = (
        "                        _now_ms = int(time.time() * 1000)\n"
        "                        with LOCK:\n"
        "                            if any(\n"
        '                                r.get("uid") == uid\n'
        '                                and r.get("type") == "gift"\n'
        '                                and r.get("id_gift") == gid\n'
        '                                and (_now_ms - int(r.get("time", 0) or 0)) < 4000\n'
        "                                for r in REQUESTS\n"
        "                            ):\n"
        "                                self._reply(200, b'{\"ok\": true, \"dedup\": true}')\n"
        "                                return"
    )
    single_dedup = (
        "                        _now_ms = int(time.time() * 1000)\n"
        "                        if any(\n"
        '                            r.get("uid") == uid\n'
        '                            and r.get("type") == "gift"\n'
        '                            and r.get("id_gift") == gid\n'
        '                            and (_now_ms - int(r.get("time", 0) or 0)) < 4000\n'
        "                            for r in REQUESTS\n"
        "                        ):\n"
        "                            self._reply(200, b'{\"ok\": true, \"dedup\": true}')\n"
        "                            return"
    )
    src = src.replace(nested_dedup, single_dedup)

    src = src.replace(
        'for r in (base, os.getcwd(), "/app", os.path.dirname(base), "/data"):',
        'for r in (base, os.getcwd(), "/app", os.path.dirname(base)):',
    )

    path.write_text(src, encoding="utf-8")
    py_compile.compile(str(path), doraise=True)
    print("bot.py обновлён и проверен через py_compile")


def remove_repo_junk(root: Path) -> None:
    removed = 0
    for pattern in JUNK_PATTERNS:
        for item in root.rglob(pattern):
            if ".git" in item.parts:
                continue
            item.unlink(missing_ok=True)
            removed += 1

    for dname in JUNK_DIRS:
        for d in list(root.rglob(dname)):
            if ".git" not in d.parts and d.is_dir():
                shutil.rmtree(d, ignore_errors=True)
                removed += 1

    data_override = Path("/data/index.html")
    if data_override.is_file():
        data_override.unlink(missing_ok=True)
        removed += 1

    print(f"Удалено лишних файлов и папок: {removed}")


def main() -> None:
    root = Path(__file__).resolve().parent
    clean_html(root / "index.html")
    patch_bot(root / "bot.py")
    remove_repo_junk(root)


if __name__ == "__main__":
    main()
