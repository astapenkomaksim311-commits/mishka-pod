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

CRASH_EPOCHS_BLOCK = """CRASH_EPOCHS_FILE = "/data/crash_epochs.json"

def _load_crash_epochs():
    data = load_json(CRASH_EPOCHS_FILE, [])
    if isinstance(data, list) and data:
        return data
    init_ep = [{"start_idx": 0, "end_idx": None, "secret": CRASH_SECRET, "revealed": False}]
    save_json(CRASH_EPOCHS_FILE, init_ep)
    return init_ep

CRASH_EPOCHS = _load_crash_epochs()

def _crash_epoch_for(idx):
    idx = int(idx)
    chosen = CRASH_EPOCHS[0]
    for ep in CRASH_EPOCHS:
        if idx >= int(ep.get("start_idx", 0)):
            chosen = ep
        else:
            break
    return chosen

def _rotate_crash_epoch(cur_idx):
    cur_idx = int(cur_idx)
    with LOCK:
        prev = CRASH_EPOCHS[-1]
        prev["end_idx"] = cur_idx - 1
        prev["revealed"] = True
        new_ep = {
            "start_idx": cur_idx,
            "end_idx": None,
            "secret": os.urandom(32).hex(),
            "revealed": False,
        }
        CRASH_EPOCHS.append(new_ep)
        _CR_MULT_CACHE.clear()
        save_json(CRASH_EPOCHS_FILE, CRASH_EPOCHS)
        return {"epoch": len(CRASH_EPOCHS) - 1, "start_idx": cur_idx}
"""

NEW_CR_MULT_AND_PROOF = """def cr_mult_of(idx):
    if idx in _CR_MULT_CACHE:
        return _CR_MULT_CACHE[idx]
    ep_secret = str(_crash_epoch_for(idx).get("secret") or CRASH_SECRET)
    digest = hmac.new(ep_secret.encode(), f"round_v2:{idx}".encode(), hashlib.sha256).hexdigest()
    r = int(digest[:12], 16) / float(0x1000000000000)
    prev = 0.0
    res = 1.01
    for top, lo, hi in CRASH_BANDS:
        if r < top:
            cnt = int(round((hi - lo) * 100)) + 1
            f = (r - prev) / (top - prev) if top > prev else 0.0
            i = min(int(f * cnt), cnt - 1)
            res = round(lo + i * 0.01, 2)
            break
        prev = top
    if len(_CR_MULT_CACHE) > 500:
        _CR_MULT_CACHE.clear()
    _CR_MULT_CACHE[idx] = res
    return res"""

NEW_CR_PROOF_FN = """def cr_proof_of(idx):
    tag = f"round_v2:{idx}"
    ep = _crash_epoch_for(idx)
    ep_secret = str(ep.get("secret") or CRASH_SECRET)
    digest = hmac.new(ep_secret.encode(), tag.encode(), hashlib.sha256).hexdigest()
    out = {"idx": idx, "mult": cr_mult_of(idx), "tag": tag, "digest": digest}
    if ep.get("revealed"):
        out["key"] = ep_secret
    return out"""

ROTATE_ROUTE_SNIPPET = """            elif self.path.startswith("/api/crash/rotate"):
                user = validate_init_data(data.get("initData", ""))
                if not user or int(user.get("id", 0)) != ADMIN_ID:
                    self._reply(403, b'{"ok": false, "error": "forbidden"}')
                    return
                ms = int(time.time() * 1000)
                cur_idx, _ph, _t, _left, _prev = cr_phase(ms)
                meta = _rotate_crash_epoch(cur_idx + 1)
                self._reply(200, json.dumps({"ok": True, "rotated": meta}).encode("utf-8"))

            elif self.path.startswith("/api/crash/state"):"""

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
.row { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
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
#live-row { display: flex; align-items: center; gap: 8px; min-height: 44px; }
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
#live-list { flex: 1; display: flex; gap: 7px; overflow-x: auto; scrollbar-width: none; }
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
.ov-inner { width: 100%; max-width: 420px; margin: 0 auto; display: flex; flex-direction: column; gap: 10px; }
.ov-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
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
.list-box { display: flex; flex-direction: column; gap: 6px; max-height: 210px; overflow-y: auto; }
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
.tw-row { display: grid; grid-template-columns: 56px 1fr 1fr 1fr; gap: 6px; align-items: center; }
.tw-door {
  height: 34px;
  border-radius: 10px;
  background: var(--card-hi);
  border: 1px solid var(--line);
  color: var(--text);
  font-size: 11.5px;
  font-weight: 800;
}
.tw-door.cur { border-color: #38bdf8; }
.tw-door.ok { background: rgba(16, 185, 129, 0.25); border-color: #34d399; }
.tw-door.boom { background: rgba(244, 63, 94, 0.28); border-color: #fb7185; }
#runner-layer { position: fixed; inset: 0; z-index: 50; display: none; background: #8ec9f5; }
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
      <div class="card" style="align-items:center">
        <div class="row" style="width:100%">
          <b>🎡 Колесо фортуны</b>
          <button type="button" class="btn-accent" id="btn-wheel">Крутить</button>
        </div>
        <canvas id="wheel-canvas" width="240" height="240" style="width:220px;height:220px;display:block"></canvas>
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
        <div class="row">
          <b>📜 Последние ставки (до 20)</b>
          <button type="button" class="chip" id="btn-bets-clear">Очистить</button>
        </div>
        <div id="my-bets-filter" class="chips">
          <button type="button" class="chip act" data-bfilter="Все">Все</button>
          <button type="button" class="chip" data-bfilter="Краш">Краш</button>
          <button type="button" class="chip" data-bfilter="Башня">Башня</button>
          <button type="button" class="chip" data-bfilter="Апгрейд">Апгрейд</button>
          <button type="button" class="chip" data-bfilter="Кейс">Кейсы</button>
          <button type="button" class="chip" data-bfilter="Кости">Кости</button>
        </div>
        <div id="my-bets-list" class="list-box"></div>
      </div>
      <div class="card">
        <b>🛡 Режим стримера и звук</b>
        <label class="switch-row"><span>Скрыть ник</span><input type="checkbox" id="sw-hide-nick"></label>
        <label class="switch-row"><span>Скрыть баланс</span><input type="checkbox" id="sw-hide-bal"></label>
        <label class="switch-row"><span>Звуковые эффекты</span><input type="checkbox" id="sw-sfx"></label>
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
    <div id="cr-proof" class="card" style="display:none;font-size:11.5px;word-break:break-all;color:var(--sub)"></div>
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
    <div id="tw-fair" class="card" style="font-size:11.5px;word-break:break-all;color:var(--sub)">Хэш раунда появится после старта.</div>
  </div>
</div>

<div id="ov-arena" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>🏟 Арена</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <div id="ar-info" class="card">Загрузка раунда…</div>
    <div id="ar-bar-wrap" style="position:relative;width:100%;height:46px;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#060c1a">
      <div id="ar-bar" style="display:flex;width:100%;height:100%"></div>
      <div id="ar-pointer" style="position:absolute;top:0;bottom:0;left:50%;width:3px;margin-left:-1.5px;background:#fde047;display:none;pointer-events:none"></div>
    </div>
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
    <div style="position:relative;width:196px;height:196px;margin:4px auto">
      <svg viewBox="0 0 220 220" width="196" height="196" style="display:block">
        <circle cx="110" cy="110" r="92" fill="none" stroke="rgba(148,197,255,0.14)" stroke-width="14"/>
        <circle id="upg-arc" cx="110" cy="110" r="92" fill="none" stroke="#38bdf8" stroke-width="14" stroke-linecap="round"/>
      </svg>
      <div id="upg-needle" style="position:absolute;inset:0;pointer-events:none;transform-origin:50% 50%">
        <div style="position:absolute;top:2px;left:50%;margin-left:-8px;width:0;height:0;border-left:8px solid transparent;border-right:8px solid transparent;border-bottom:18px solid #fde047"></div>
      </div>
      <div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;pointer-events:none">
        <b id="upg-pct" style="font-size:28px;font-variant-numeric:tabular-nums">—</b>
        <small id="upg-mult" style="color:var(--sub);font-weight:800">×1.00</small>
      </div>
    </div>
    <input id="upg-amt" class="field" type="number" min="1" max="100" value="10">
    <div id="upg-meta" class="card">Выбери подарок</div>
    <button type="button" class="btn-accent" id="upg-roll">Крутить апгрейд</button>
    <div id="upg-gifts" class="grid3"></div>
  </div>
</div>

<div id="ov-cases" class="overlay">
  <div class="ov-inner">
    <div class="ov-head"><h2>📦 Кейсы</h2><button type="button" class="close-x" data-close="1">✕</button></div>
    <div id="case-reel" style="position:relative;width:100%;height:86px;overflow:hidden;border-radius:14px;background:#060c1a;border:1px solid var(--line)">
      <div style="position:absolute;top:0;bottom:0;left:50%;width:2px;margin-left:-1px;background:#fde047;z-index:2;pointer-events:none"></div>
      <div id="case-track" style="display:flex;align-items:center;gap:6px;height:100%;padding:0 6px;will-change:transform"></div>
    </div>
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
    <div class="card" style="display:grid;grid-template-columns:1fr auto 1fr;align-items:center;text-align:center">
      <div>
        <small style="color:var(--sub)">Ты · <b id="dice-my-sum">—</b></small>
        <div style="display:flex;justify-content:center;gap:6px;margin-top:6px">
          <span id="die-m0" style="width:40px;height:40px;border-radius:10px;background:#f8fafc;color:#0f172a;font-size:20px;font-weight:900;display:inline-flex;align-items:center;justify-content:center">?</span>
          <span id="die-m1" style="width:40px;height:40px;border-radius:10px;background:#f8fafc;color:#0f172a;font-size:20px;font-weight:900;display:inline-flex;align-items:center;justify-content:center">?</span>
        </div>
      </div>
      <b style="color:var(--gold)">VS</b>
      <div>
        <small style="color:var(--sub)">Соперник · <b id="dice-bot-sum">—</b></small>
        <div style="display:flex;justify-content:center;gap:6px;margin-top:6px">
          <span id="die-b0" style="width:40px;height:40px;border-radius:10px;background:#e2e8f0;color:#0f172a;font-size:20px;font-weight:900;display:inline-flex;align-items:center;justify-content:center">?</span>
          <span id="die-b1" style="width:40px;height:40px;border-radius:10px;background:#e2e8f0;color:#0f172a;font-size:20px;font-weight:900;display:inline-flex;align-items:center;justify-content:center">?</span>
        </div>
      </div>
    </div>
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
  var CRASH_BANDS = [
    [120 / 1000, 1.01, 1.05],
    [600 / 1000, 1.06, 1.50],
    [800 / 1000, 1.51, 2.00],
    [900 / 1000, 2.01, 3.00],
    [955 / 1000, 3.01, 5.00],
    [980 / 1000, 5.01, 8.00],
    [992 / 1000, 8.01, 12.00],
    [998 / 1000, 12.01, 18.00],
    [1.000,      18.01, 25.00]
  ];
  var WHEEL_SECTORS = [
    { v: 2, bg: "#2563eb" }, { v: 5, bg: "#7c3aed" },
    { v: 1, bg: "#0d9488" }, { v: 10, bg: "#d97706" },
    { v: 3, bg: "#db2777" }, { v: 50, bg: "#dc2626" },
    { v: 15, bg: "#16a34a" }, { v: 5, bg: "#ea580c" }
  ];
  var ARENA_COLORS = ["#2563eb", "#059669", "#e11d48", "#7c3aed"];
  var BETS_STORE_KEY = "mishka_bets_v1";
  var BETS_LIMIT = 20;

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

  var sfxOn = localStorage.getItem("sfxOn") !== "0";
  var sfxCtx = null;

  function playSfx(kind) {
    if (!sfxOn) return;
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!sfxCtx) sfxCtx = new AC();
    if (sfxCtx.state === "suspended") {
      sfxCtx.resume().catch(function () {});
    }
    var map = {
      tap:  [540, 680, 0.055, "sine", 0.04],
      bet:  [440, 660, 0.09, "triangle", 0.055],
      win:  [660, 1180, 0.19, "triangle", 0.06],
      loss: [260, 140, 0.16, "sine", 0.05]
    };
    var spec = map[kind] || map.tap;
    var t0 = sfxCtx.currentTime;
    var osc = sfxCtx.createOscillator();
    var gain = sfxCtx.createGain();
    osc.type = spec[3];
    osc.frequency.setValueAtTime(spec[0], t0);
    osc.frequency.exponentialRampToValueAtTime(spec[1], t0 + spec[2]);
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.linearRampToValueAtTime(spec[4], t0 + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.0001, t0 + spec[2] + 0.03);
    osc.connect(gain);
    gain.connect(sfxCtx.destination);
    osc.start(t0);
    osc.stop(t0 + spec[2] + 0.04);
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

  async function sha256Hex(text) {
    var buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(String(text)));
    return Array.from(new Uint8Array(buf)).map(function (b) {
      return b.toString(16).padStart(2, "0");
    }).join("");
  }

  async function hmacSha256Hex(secretKey, message) {
    var enc = new TextEncoder();
    var cryptoKey = await crypto.subtle.importKey(
      "raw",
      enc.encode(String(secretKey)),
      { name: "HMAC", hash: "SHA-256" },
      false,
      ["sign"]
    );
    var sig = await crypto.subtle.sign("HMAC", cryptoKey, enc.encode(String(message)));
    return Array.from(new Uint8Array(sig)).map(function (b) {
      return b.toString(16).padStart(2, "0");
    }).join("");
  }

  function multFromDigest(digest) {
    var hex = String(digest || "").slice(0, 12);
    if (hex.length !== 12) return null;
    var r = parseInt(hex, 16) / 0x1000000000000;
    var prev = 0;
    for (var i = 0; i < CRASH_BANDS.length; i++) {
      var top = CRASH_BANDS[i][0];
      var lo = CRASH_BANDS[i][1];
      var hi = CRASH_BANDS[i][2];
      if (r < top) {
        var cnt = Math.round((hi - lo) * 100) + 1;
        var f = top > prev ? (r - prev) / (top - prev) : 0;
        var idx = Math.min(Math.floor(f * cnt), cnt - 1);
        return Math.round((lo + idx * 0.01) * 100) / 100;
      }
      prev = top;
    }
    return 1.01;
  }

  var activeBetFilter = "Все";

  function loadMyBets() {
    try {
      var parsed = JSON.parse(localStorage.getItem(BETS_STORE_KEY) || "[]");
      return Array.isArray(parsed) ? parsed.slice(0, BETS_LIMIT) : [];
    } catch (e) {
      return [];
    }
  }

  function renderMyBets() {
    var box = $("my-bets-list");
    if (!box) return;
    var items = loadMyBets().filter(function (it) {
      return activeBetFilter === "Все" || it.mode === activeBetFilter;
    });
    if (!items.length) {
      box.innerHTML = '<div class="list-row"><span>Записей в этом разделе пока нет</span></div>';
      return;
    }
    box.innerHTML = items.map(function (it) {
      var net = Number(it.win || 0) - Number(it.bet || 0);
      var sign = net > 0 ? "+" : "";
      var col = net > 0 ? "var(--ok)" : (net < 0 ? "var(--err)" : "var(--sub)");
      return '<div class="list-row"><span>' + esc(it.mode) + " · " + it.bet + " ⭐" +
        (it.note ? (" · " + esc(it.note)) : "") +
        '</span><b style="color:' + col + '">' + sign + net + " ⭐</b></div>";
    }).join("");
  }

  function recordBet(mode, bet, win, note) {
    var items = loadMyBets();
    items.unshift({
      t: Date.now(),
      mode: String(mode || "Игра"),
      bet: Math.max(0, Math.round(Number(bet) || 0)),
      win: Math.max(0, Math.round(Number(win) || 0)),
      note: String(note || "")
    });
    if (items.length > BETS_LIMIT) items.length = BETS_LIMIT;
    try {
      localStorage.setItem(BETS_STORE_KEY, JSON.stringify(items));
    } catch (e) {}
    renderMyBets();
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
    $("sw-sfx").checked = sfxOn;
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
    if (name === "profile") renderMyBets();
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

  var upgBusy = false;
  var upgAngle = 0;

  function renderUpgrade() {
    var amt = Math.max(1, Math.min(100, parseInt($("upg-amt").value, 10) || 10));
    $("upg-gifts").innerHTML = UPGRADE_GIFTS.map(function (g) {
      var sel = g.id === app.selectedUpg ? " act" : "";
      return '<button type="button" class="chip' + sel + '" style="height:auto;padding:8px 4px;border-radius:12px" data-upg="' + g.id + '">' +
        g.emoji + "<br>" + esc(g.name) + "<br>" + g.price + " ⭐</button>";
    }).join("");
    var g = giftMeta(app.selectedUpg);
    var chance = Math.min(95, Math.max(1, (amt / g.price) * 92));
    var circ = 2 * Math.PI * 92;
    var sweep = chance * 3.6;
    var arc = $("upg-arc");
    arc.setAttribute("stroke-dasharray", ((sweep / 360) * circ).toFixed(1) + " " + circ.toFixed(1));
    arc.style.transformOrigin = "110px 110px";
    arc.style.transform = "rotate(" + (-90 - sweep / 2).toFixed(2) + "deg)";
    $("upg-pct").textContent = chance.toFixed(1) + "%";
    $("upg-mult").textContent = "×" + (g.price / amt).toFixed(2);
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

  var crParticles = [];
  var crWasFly = false;
  var crashProofs = [];

  function spawnCrashBurst(x, y) {
    crParticles = [];
    var cols = ["#ffffff", "#fde047", "#fb923c", "#fb7185", "#38bdf8"];
    for (var i = 0; i < 32; i++) {
      var a = (Math.PI * 2 * i) / 32 + (Math.random() - 0.5) * 0.25;
      var sp = 1.4 + Math.random() * 3.8;
      crParticles.push({
        x: x,
        y: y,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp - 0.8,
        r: 2 + Math.random() * 2.5,
        life: 1,
        c: cols[i % cols.length]
      });
    }
  }

  function drawRocketShape(ctx, x, y, ang, flying) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(ang);
    if (flying) {
      var fl = 18 + Math.sin(Date.now() * 0.04) * 6;
      var fg = ctx.createLinearGradient(-12, 0, -12 - fl, 0);
      fg.addColorStop(0, "#ffffff");
      fg.addColorStop(0.45, "#fde047");
      fg.addColorStop(1, "rgba(249,115,22,0)");
      ctx.fillStyle = fg;
      ctx.beginPath();
      ctx.moveTo(-12, -5);
      ctx.lineTo(-12 - fl, 0);
      ctx.lineTo(-12, 5);
      ctx.closePath();
      ctx.fill();
    }
    ctx.fillStyle = "#f43f5e";
    ctx.beginPath();
    ctx.moveTo(-4, -6);
    ctx.lineTo(-14, -14);
    ctx.lineTo(-11, -4);
    ctx.closePath();
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(-4, 6);
    ctx.lineTo(-14, 14);
    ctx.lineTo(-11, 4);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = "#e2e8f0";
    ctx.beginPath();
    ctx.moveTo(-12, -7);
    ctx.quadraticCurveTo(6, -9, 20, 0);
    ctx.quadraticCurveTo(6, 9, -12, 7);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = "#0f172a";
    ctx.beginPath();
    ctx.arc(2, 0, 3.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawCrashCanvas(mult, phase) {
    var cv = $("cr-canvas");
    var ctx = cv.getContext("2d");
    var w = cv.width;
    var h = cv.height;
    var flying = phase === "fly";
    var p = flying ? Math.min(1, Math.log(Math.max(1, mult)) / Math.log(25)) : 0;
    var sx = 28;
    var sy = h - 24;
    var ex = sx + (w - 58) * p;
    var ey = sy - (h - 58) * Math.pow(p, 0.78);
    var cx = sx + (ex - sx) * 0.6;
    var cy = sy - (sy - ey) * 0.12;

    if (crWasFly && !flying) {
      spawnCrashBurst(ex, ey);
    }
    crWasFly = flying;

    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = "#060c1a";
    ctx.fillRect(0, 0, w, h);

    if (flying) {
      var fill = ctx.createLinearGradient(0, ey, 0, sy);
      fill.addColorStop(0, "rgba(56,189,248,0.26)");
      fill.addColorStop(1, "rgba(6,12,26,0)");
      ctx.fillStyle = fill;
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.quadraticCurveTo(cx, cy, ex, ey);
      ctx.lineTo(ex, sy);
      ctx.closePath();
      ctx.fill();

      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 3.5;
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.quadraticCurveTo(cx, cy, ex, ey);
      ctx.stroke();
    }

    drawRocketShape(ctx, ex, ey, flying ? Math.atan2(ey - cy, ex - cx) : -0.22, flying);

    for (var i = crParticles.length - 1; i >= 0; i--) {
      var pt = crParticles[i];
      pt.x += pt.vx;
      pt.y += pt.vy;
      pt.vy += 0.08;
      pt.life -= 0.035;
      if (pt.life <= 0) {
        crParticles.splice(i, 1);
        continue;
      }
      ctx.globalAlpha = pt.life;
      ctx.fillStyle = pt.c;
      ctx.beginPath();
      ctx.arc(pt.x, pt.y, pt.r * pt.life, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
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
    crashProofs = Array.isArray(r.proofs) ? r.proofs.slice(0, 12) : [];
    $("cr-hist").innerHTML = (r.hist || []).slice(0, 12).map(function (x, i) {
      return '<button type="button" class="chip" data-pidx="' + i + '">' + Number(x).toFixed(2) + "x</button>";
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

  var arenaAnimRoundId = -1;

  async function showTowerFair(hash, seed) {
    var box = $("tw-fair");
    if (!box) return;
    if (!hash) {
      box.textContent = "Хэш раунда появится после старта.";
      return;
    }
    if (!seed) {
      box.textContent = "Хэш до старта: " + hash + " (seed раскроется после раунда)";
      return;
    }
    try {
      var calc = await sha256Hex(seed);
      var ok = calc === hash;
      box.textContent =
        "Хэш: " + hash +
        " · Seed: " + seed +
        " · SHA-256(seed): " + calc +
        (ok ? " · ✓ Совпало" : " · ✕ Не совпало");
    } catch (e) {
      box.textContent = "Хэш: " + hash + " · Seed: " + seed;
    }
  }

  function renderTower(boomDoor, safeDoor, boomFloor) {
    var g = app.towerGame;
    var curFloor = g ? Number(g.floor || 0) : -1;
    var rows = [];
    for (var f = 0; f < 9; f++) {
      var mult = TOWER_MULTS[f];
      var isCurrent = !!(g && f === curFloor);
      var isPassed = !!(g && f < curFloor);
      var rowBg = isCurrent
        ? "background:rgba(56,189,248,0.12);border-radius:10px;padding:2px;"
        : (isPassed ? "background:rgba(52,211,153,0.08);border-radius:10px;padding:2px;" : "");
      var badgeCol = isCurrent ? "#7dd3fc" : (isPassed ? "#6ee7b7" : "var(--sub)");
      var btns = "";
      for (var d = 0; d < 3; d++) {
        var cls = "tw-door";
        var lbl = "×" + mult;
        var dis = !isCurrent;
        if (isPassed && g.path && g.path[f] === d) {
          cls += " ok";
          lbl = "✓ ×" + mult;
        }
        if (boomFloor === f) {
          if (d === boomDoor) {
            cls += " boom";
            lbl = "💣";
          } else if (d === safeDoor) {
            cls += " ok";
            lbl = "✓";
          }
        }
        if (isCurrent) cls += " cur";
        btns += '<button type="button" class="' + cls + '" data-door="' + d + '"' + (dis ? " disabled" : "") + ">" + lbl + "</button>";
      }
      rows.push(
        '<div class="tw-row" style="' + rowBg + '">' +
        '<span style="font-size:11px;font-weight:800;color:' + badgeCol + '">' + (f + 1) + " · ×" + mult + "</span>" +
        btns + "</div>"
      );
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
    if (app.towerGame && app.towerGame.hash) {
      showTowerFair(app.towerGame.hash, "");
    }
    renderTower(-1, -1, -1);
  }

  function animateArenaWinner(rnd) {
    var ptr = $("ar-pointer");
    var players = Array.isArray(rnd.players) ? rnd.players : [];
    var res = rnd.result;
    if (!ptr || !players.length || !res) return;

    var total = 0;
    for (var i = 0; i < players.length; i++) {
      total += Number(players[i].stake || 0);
    }
    if (total <= 0) return;

    var acc = 0;
    var targetPct = 50;
    for (var j = 0; j < players.length; j++) {
      var share = (Number(players[j].stake || 0) / total) * 100;
      if (String(players[j].uid) === String(res.uid)) {
        targetPct = acc + share * 0.5;
        break;
      }
      acc += share;
    }

    ptr.style.display = "block";
    var t0 = performance.now();
    var dur = 2200;
    function step(now) {
      var k = Math.min(1, (now - t0) / dur);
      var ease = 1 - Math.pow(1 - k, 3.4);
      var sweep = ((1 - ease) * 300 + targetPct) % 100;
      ptr.style.left = (k < 1 ? sweep : targetPct).toFixed(2) + "%";
      if (k < 1) {
        requestAnimationFrame(step);
      } else {
        $("ar-info").textContent =
          "Победитель: " + res.name + " · +" + res.win + " ⭐ (шанс " + res.chance + "%)";
      }
    }
    requestAnimationFrame(step);
  }

  async function pollArena() {
    var r = await apiPost("/api/arena/state");
    if (!r || !r.ok) return;
    if (r.stars != null) { app.stars = r.stars; renderHud(); }
    var rnd = r.round;
    var bar = $("ar-bar");
    var ptr = $("ar-pointer");
    if (!rnd) {
      bar.innerHTML = "";
      ptr.style.display = "none";
      $("ar-info").textContent = "Ожидание первой ставки (10–500 ⭐).";
      $("ar-players").innerHTML = "";
      return;
    }

    var players = Array.isArray(rnd.players) ? rnd.players : [];
    bar.innerHTML = players.map(function (p, i) {
      var w = Math.max(8, Number(p.chance || 0));
      return (
        '<div style="width:' + w + "%;background:" + ARENA_COLORS[i % ARENA_COLORS.length] +
        ';display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:10.5px;font-weight:900;overflow:hidden;white-space:nowrap;padding:0 3px">' +
        "<span>" + esc(p.name) + "</span><span>" + p.chance + "%</span></div>"
      );
    }).join("");

    if (rnd.phase === "countdown") {
      ptr.style.display = "none";
      $("ar-info").textContent =
        "Раунд #" + rnd.id + " · Банк: " + rnd.total + " ⭐ · " +
        (rnd.left == null ? "Ждём 2-го игрока" : ("До старта: " + rnd.left + " с"));
    } else if (rnd.result && arenaAnimRoundId !== rnd.id) {
      arenaAnimRoundId = rnd.id;
      animateArenaWinner(rnd);
    }

    $("ar-players").innerHTML = players.map(function (p, i) {
      return (
        '<div class="list-row"><span><span style="display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;background:' +
        ARENA_COLORS[i % ARENA_COLORS.length] + '"></span>' + esc(p.name) + " · " + p.stake +
        " ⭐</span><b>" + p.chance + "%</b></div>"
      );
    }).join("");
  }

  var wheelDeg = 0;
  var wheelBusy = false;

  function drawWheelCanvas(deg) {
    var cv = $("wheel-canvas");
    if (!cv) return;
    var ctx = cv.getContext("2d");
    var cx = cv.width / 2;
    var cy = cv.height / 2;
    var R = cx - 14;
    var seg = (Math.PI * 2) / 8;

    ctx.clearRect(0, 0, cv.width, cv.height);
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate((deg * Math.PI) / 180);
    for (var i = 0; i < 8; i++) {
      var a0 = -Math.PI / 2 + i * seg - seg / 2;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, R, a0, a0 + seg);
      ctx.closePath();
      ctx.fillStyle = WHEEL_SECTORS[i].bg;
      ctx.fill();
      ctx.strokeStyle = "rgba(255,255,255,0.75)";
      ctx.lineWidth = 2;
      ctx.stroke();

      ctx.save();
      ctx.rotate(a0 + seg / 2);
      ctx.translate(R * 0.64, 0);
      ctx.rotate(Math.PI / 2);
      ctx.fillStyle = "#ffffff";
      ctx.font = "900 15px sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(WHEEL_SECTORS[i].v + "⭐", 0, 0);
      ctx.restore();
    }
    ctx.restore();

    ctx.fillStyle = "#fde047";
    ctx.beginPath();
    ctx.moveTo(cx - 10, 2);
    ctx.lineTo(cx + 10, 2);
    ctx.lineTo(cx, 20);
    ctx.closePath();
    ctx.fill();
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
          playSfx("loss");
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
        playSfx("tap");
        toast("Счёт открыт");
      } else {
        playSfx("loss");
        toast("Сумма пополнения: 1–500 ⭐", true);
      }
    } else {
      var w = await apiPost("/api/request", { req: { type: "stars", n: amt } });
      if (w && w.ok) {
        await syncProfile();
        closeAllOverlays();
        playSfx("win");
        toast("Заявка на вывод отправлена");
      } else {
        playSfx("loss");
        toast("Проверь баланс и лимит 50–1000 ⭐", true);
      }
    }
  });

  $("btn-daily").addEventListener("click", async function () {
    var r = await apiPost("/api/bonus/daily");
    if (r && r.ok) {
      app.stars = r.stars;
      renderHud();
      playSfx("win");
      toast("+" + r.reward + " ⭐ (серия " + r.streak + SLASH + "7)");
    } else {
      playSfx("loss");
      toast("Бонус уже получен сегодня", true);
    }
  });

  $("btn-wheel").addEventListener("click", async function () {
    if (wheelBusy) return;
    wheelBusy = true;
    $("btn-wheel").disabled = true;
    var r = await apiPost("/api/bonus/wheel");
    if (!r || !r.ok) {
      wheelBusy = false;
      $("btn-wheel").disabled = false;
      playSfx("loss");
      toast("Спин уже использован сегодня", true);
      return;
    }
    var idx = ((Number(r.idx) || 0) % 8 + 8) % 8;
    var centerDeg = (360 - idx * 45) % 360;
    var curMod = ((wheelDeg % 360) + 360) % 360;
    var target = wheelDeg + 1800 + ((centerDeg - curMod + 360) % 360);
    var start = wheelDeg;
    var t0 = performance.now();
    var dur = 3000;
    function step(now) {
      var k = Math.min(1, (now - t0) / dur);
      wheelDeg = start + (target - start) * (1 - Math.pow(1 - k, 3.6));
      drawWheelCanvas(wheelDeg);
      if (k < 1) {
        requestAnimationFrame(step);
        return;
      }
      wheelBusy = false;
      $("btn-wheel").disabled = false;
      app.stars = r.stars;
      renderHud();
      $("wheel-result").textContent = "Выпало: +" + r.reward + " ⭐";
      playSfx("win");
      toast("Колесо: +" + r.reward + " ⭐");
    }
    requestAnimationFrame(step);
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
      playSfx("win");
      toast("Забрано наград: " + r.count);
    } else {
      toast("Нет доступных наград", true);
    }
  });
  $("btn-ref-copy").addEventListener("click", function () {
    var link = $("ref-link").value;
    if (navigator.clipboard) navigator.clipboard.writeText(link).catch(function () {});
    playSfx("tap");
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
      playSfx("win");
      toast("Промокод: +" + r.reward + " ⭐");
    } else {
      playSfx("loss");
      toast("Промокод не подошёл", true);
    }
  });

  $("avatar-chips").addEventListener("click", function (e) {
    var b = e.target && e.target.closest ? e.target.closest("[data-ava]") : null;
    if (!b) return;
    app.avatar = b.getAttribute("data-ava");
    renderAvatars();
    syncProfile();
    playSfx("tap");
  });
  $("my-bets-filter").addEventListener("click", function (e) {
    var btn = e.target && e.target.closest ? e.target.closest("[data-bfilter]") : null;
    if (!btn) return;
    activeBetFilter = btn.getAttribute("data-bfilter") || "Все";
    $("my-bets-filter").querySelectorAll("[data-bfilter]").forEach(function (el) {
      el.classList.toggle("act", el === btn);
    });
    renderMyBets();
    playSfx("tap");
  });
  $("btn-bets-clear").addEventListener("click", function () {
    try { localStorage.removeItem(BETS_STORE_KEY); } catch (e) {}
    renderMyBets();
    playSfx("tap");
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
  $("sw-sfx").addEventListener("change", function (e) {
    sfxOn = !!e.target.checked;
    localStorage.setItem("sfxOn", sfxOn ? "1" : "0");
    if (sfxOn) playSfx("tap");
  });
  $("btn-open-admin").addEventListener("click", function () { openOverlay("admin"); });

  $("cr-hist").addEventListener("click", function (e) {
    var chip = e.target && e.target.closest ? e.target.closest("[data-pidx]") : null;
    if (!chip) return;
    var pf = crashProofs[parseInt(chip.getAttribute("data-pidx"), 10)];
    var box = $("cr-proof");
    if (!pf || !box) return;
    var calc = multFromDigest(pf.digest);
    var match = calc != null && Math.abs(calc - Number(pf.mult)) < 0.001;
    var revealedKey = String(pf.key || pf.secret || "");
    box.style.display = "flex";
    box.innerHTML =
      '<div class="row"><b>Раунд #' + esc(pf.idx) + " · " + Number(pf.mult).toFixed(2) + "x</b>" +
      '<button type="button" class="chip" id="cr-proof-copy">Копировать digest</button></div>' +
      "<span>tag: " + esc(pf.tag) + "</span>" +
      "<span>HMAC-SHA256: " + esc(pf.digest) + "</span>" +
      "<span>Пересчёт по digest: " + (calc != null ? calc.toFixed(2) + "x" : "—") +
      (match ? " · ✓ Совпало" : " · ✕ Не совпало") + "</span>" +
      '<div class="row"><input id="cr-proof-key" class="field" style="height:34px;font-size:12px" type="text" placeholder="Ключ раунда (secret)" value="' + esc(revealedKey) + '">' +
      '<button type="button" class="chip act" id="cr-proof-verify">Проверить HMAC</button></div>' +
      '<span id="cr-proof-hmac"></span>';

    $("cr-proof-copy").onclick = function () {
      if (navigator.clipboard) navigator.clipboard.writeText(String(pf.digest || "")).catch(function () {});
      playSfx("tap");
      toast("Digest скопирован");
    };

    async function runHmacCheck() {
      var out = $("cr-proof-hmac");
      var key = ($("cr-proof-key").value || "").trim();
      if (!key) {
        out.textContent = "Вставь раскрытый серверный ключ для проверки подписи.";
        return;
      }
      if (!window.crypto || !crypto.subtle) {
        out.textContent = "Web Crypto API недоступен в этом окружении.";
        return;
      }
      try {
        var signed = await hmacSha256Hex(key, pf.tag);
        var ok = signed === String(pf.digest || "").toLowerCase();
        out.textContent = "HMAC: " + signed + (ok ? " · ✓ Подпись совпала" : " · ✕ Подпись не совпала");
      } catch (err) {
        out.textContent = "Ошибка вычисления HMAC-SHA256.";
      }
    }

    $("cr-proof-verify").onclick = runHmacCheck;
    if (revealedKey) runHmacCheck();
    playSfx("tap");
  });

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
      if (r && r.ok) {
        app.stars = r.stars;
        renderHud();
        pollCrash();
        playSfx("bet");
        toast("Ставка принята");
      } else {
        playSfx("loss");
        toast("Не удалось поставить", true);
      }
    } else if (d.phase === "fly") {
      var slots = Array.isArray(d.mySlots) ? d.mySlots : [d.me || null, null];
      var slotAmt = slots[app.crashSlot] ? Number(slots[app.crashSlot].amt || 0) : 0;
      var c = await apiPost("/api/crash/cashout", { slot: app.crashSlot, idx: d.idx });
      if (c && c.ok) {
        app.stars = c.stars;
        recordBet("Краш", slotAmt, c.win, Number(c.mult).toFixed(2) + "x");
        renderHud();
        pollCrash();
        playSfx("win");
        toast("Забрано: +" + c.win + " ⭐");
      } else {
        playSfx("loss");
        toast("Раунд уже завершён", true);
      }
    }
  });
  $("cr-cancel").addEventListener("click", async function () {
    var r = await apiPost("/api/crash/cancel", { slot: app.crashSlot });
    if (r && r.ok) {
      app.stars = r.stars;
      renderHud();
      pollCrash();
      playSfx("tap");
      toast("Ставка отменена");
    }
  });

  $("tw-start").addEventListener("click", async function () {
    var bet = parseInt($("tw-amt").value, 10) || 10;
    var r = await apiPost("/api/tower/start", { bet: bet });
    if (r && r.ok) {
      app.stars = r.stars;
      app.towerGame = { bet: bet, floor: 0, path: [], hash: r.game.hash };
      showTowerFair(r.game.hash, "");
      renderHud();
      renderTower(-1, -1, -1);
      playSfx("bet");
    } else {
      playSfx("loss");
      toast("Не удалось начать башню", true);
    }
  });
  $("tw-cash").addEventListener("click", async function () {
    var bet = app.towerGame ? app.towerGame.bet : 0;
    var r = await apiPost("/api/tower/cashout");
    if (r && r.ok) {
      app.stars = r.stars;
      app.towerGame = null;
      showTowerFair(r.hash, r.seed);
      recordBet("Башня", bet, r.win, r.mult + "x");
      renderHud();
      renderTower(-1, -1, -1);
      playSfx("win");
      toast("Башня: +" + r.win + " ⭐");
    }
  });
  $("tw-board").addEventListener("click", async function (e) {
    var btn = e.target && e.target.closest ? e.target.closest("[data-door]") : null;
    if (!btn || btn.disabled || !app.towerGame) return;
    var door = parseInt(btn.getAttribute("data-door"), 10);
    var bet = app.towerGame.bet;
    var r = await apiPost("/api/tower/pick", { door: door });
    if (!r || !r.ok) return;
    if (r.boom) {
      var bf = r.floor;
      app.towerGame = null;
      showTowerFair(r.hash, r.seed);
      recordBet("Башня", bet, 0, "этаж " + (bf + 1));
      renderTower(door, r.safe, bf);
      playSfx("loss");
      toast("Ловушка!", true);
    } else if (r.top) {
      app.stars = r.stars;
      app.towerGame = null;
      showTowerFair(r.hash, r.seed);
      recordBet("Башня", bet, r.win, r.mult + "x");
      renderHud();
      renderTower(-1, -1, -1);
      playSfx("win");
      toast("Джекпот башни: +" + r.win + " ⭐");
    } else {
      app.towerGame.floor = r.floor;
      app.towerGame.path.push(door);
      renderTower(-1, -1, -1);
      playSfx("tap");
    }
  });

  $("ar-bet").addEventListener("click", async function () {
    var stake = parseInt($("ar-amt").value, 10) || 10;
    var r = await apiPost("/api/arena/bet", { stake: stake });
    if (r && r.ok) {
      app.stars = r.stars;
      renderHud();
      pollArena();
      playSfx("bet");
      toast("Ставка на арене принята");
    } else {
      playSfx("loss");
      toast("Не удалось войти в раунд", true);
    }
  });
  $("ar-cancel").addEventListener("click", async function () {
    var r = await apiPost("/api/arena/cancel");
    if (r && r.ok) {
      await syncProfile();
      pollArena();
      playSfx("tap");
      toast("Ставка отменена");
    }
  });

  $("upg-amt").addEventListener("input", renderUpgrade);
  $("upg-gifts").addEventListener("click", function (e) {
    var b = e.target && e.target.closest ? e.target.closest("[data-upg]") : null;
    if (!b) return;
    app.selectedUpg = b.getAttribute("data-upg");
    renderUpgrade();
    playSfx("tap");
  });
  $("upg-roll").addEventListener("click", async function () {
    if (upgBusy) return;
    var stake = Math.max(1, Math.min(100, parseInt($("upg-amt").value, 10) || 10));
    upgBusy = true;
    $("upg-roll").disabled = true;
    var r = await apiPost("/api/upgrade/roll", { stake: stake, gift_id: app.selectedUpg });
    if (!r || !r.ok) {
      upgBusy = false;
      $("upg-roll").disabled = false;
      playSfx("loss");
      toast("Не хватает звёзд или неверная ставка", true);
      return;
    }
    var sweep = Math.min(95, Math.max(1, Number(r.chance) || 10)) * 3.6;
    var stopMod = r.win
      ? (-sweep / 2 + 2 + Math.random() * Math.max(0.5, sweep - 4))
      : (sweep / 2 + 3 + Math.random() * Math.max(1, 360 - sweep - 6));
    var curMod = ((upgAngle % 360) + 360) % 360;
    var target = upgAngle + 1440 + (((stopMod - curMod) % 360) + 360) % 360;
    var start = upgAngle;
    var t0 = performance.now();
    var dur = 2400;
    function step(now) {
      var k = Math.min(1, (now - t0) / dur);
      var ease = 1 - Math.pow(1 - k, 3.6);
      upgAngle = start + (target - start) * ease;
      $("upg-needle").style.transform = "rotate(" + (upgAngle % 360).toFixed(2) + "deg)";
      if (k < 1) {
        requestAnimationFrame(step);
        return;
      }
      upgBusy = false;
      $("upg-roll").disabled = false;
      app.stars = r.stars;
      if (r.win && r.gift) {
        app.inv.push(String(r.gift.id));
        recordBet("Апгрейд", stake, r.gift.price, r.gift.name);
        playSfx("win");
        toast("Выигран подарок: " + r.gift.name);
      } else {
        recordBet("Апгрейд", stake, 0, "");
        playSfx("loss");
        toast("Не повезло", true);
      }
      renderHud();
    }
    requestAnimationFrame(step);
  });

  var caseBusy = false;
  var casePrices = { basic: 25, rare: 100, legend: 500 };

  document.querySelectorAll("[data-case]").forEach(function (btn) {
    btn.addEventListener("click", async function () {
      if (caseBusy) return;
      var tier = btn.getAttribute("data-case");
      var price = casePrices[tier] || 25;
      caseBusy = true;
      $("case-out").textContent = "Крутим барабан…";

      var r = await apiPost("/api/case/open", { tier: tier });
      if (!r || !r.ok) {
        caseBusy = false;
        playSfx("loss");
        toast("Не хватает звёзд", true);
        return;
      }

      var strip = Array.isArray(r.strip) && r.strip.length ? r.strip : [r.win || 0];
      var winIdx = Math.max(0, Math.min(strip.length - 1, Number(r.winIdx != null ? r.winIdx : 0)));
      var track = $("case-track");
      track.style.transform = "translate3d(0,0,0)";
      track.innerHTML = strip.map(function (val) {
        var v = Number(val) || 0;
        var hot = v >= price;
        var bg = hot ? "rgba(254,240,138,0.16)" : "var(--card-hi)";
        var bd = hot ? "rgba(254,240,138,0.65)" : "var(--line)";
        var col = hot ? "var(--gold)" : "var(--text)";
        return (
          '<div style="flex:0 0 72px;height:68px;border-radius:12px;background:' + bg +
          ";border:1px solid " + bd + ";color:" + col +
          ';display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:12px;font-weight:900">' +
          "<span>" + (v > 0 ? "⭐" : "—") + "</span>" +
          "<span>" + (v > 0 ? (v + " ⭐") : "Пусто") + "</span></div>"
        );
      }).join("");

      var reelW = $("case-reel").clientWidth || 320;
      var targetX = -(6 + winIdx * 78 + 36 - reelW / 2);
      var t0 = performance.now();
      var dur = 3200;

      function stepReel(now) {
        var k = Math.min(1, (now - t0) / dur);
        var ease = 1 - Math.pow(1 - k, 4.2);
        track.style.transform = "translate3d(" + (targetX * ease).toFixed(2) + "px,0,0)";
        if (k < 1) {
          requestAnimationFrame(stepReel);
          return;
        }
        caseBusy = false;
        app.stars = r.stars;
        recordBet("Кейс", price, r.win || 0, tier);
        renderHud();
        playSfx(r.win > 0 ? "win" : "loss");
        $("case-out").textContent = r.win > 0 ? ("Выигрыш: +" + r.win + " ⭐") : "Пусто";
      }
      requestAnimationFrame(stepReel);
    });
  });

  var diceBusy = false;

  $("dice-roll").addEventListener("click", async function () {
    if (diceBusy) return;
    var bet = parseInt($("dice-amt").value, 10) || 10;
    diceBusy = true;
    $("dice-roll").disabled = true;
    $("dice-out").textContent = "Бросаем кубики…";

    var r = await apiPost("/api/dice", { bet: bet });
    if (!r || !r.ok) {
      diceBusy = false;
      $("dice-roll").disabled = false;
      playSfx("loss");
      toast("Не хватает звёзд или слишком быстро", true);
      return;
    }

    var els = [$("die-m0"), $("die-m1"), $("die-b0"), $("die-b1")];
    var myDice = Array.isArray(r.myDice) && r.myDice.length >= 2 ? r.myDice : Array(1, 1);
    var botDice = Array.isArray(r.botDice) && r.botDice.length >= 2 ? r.botDice : Array(1, 1);
    var t0 = performance.now();
    var dur = 750;
    var lastTick = 0;

    function stepDice(now) {
      var k = Math.min(1, (now - t0) / dur);
      if (k < 1) {
        if (now - lastTick >= 65) {
          lastTick = now;
          for (var i = 0; i < els.length; i++) {
            els[i].textContent = String(1 + Math.floor(Math.random() * 6));
          }
        }
        var wob = Math.sin(k * Math.PI * 6) * 10;
        for (var j = 0; j < els.length; j++) {
          els[j].style.transform = "rotate(" + wob.toFixed(1) + "deg)";
        }
        requestAnimationFrame(stepDice);
        return;
      }

      for (var m = 0; m < els.length; m++) {
        els[m].style.transform = "";
      }
      els[0].textContent = String(myDice[0]);
      els[1].textContent = String(myDice[1]);
      els[2].textContent = String(botDice[0]);
      els[3].textContent = String(botDice[1]);
      $("dice-my-sum").textContent = String(r.you);
      $("dice-bot-sum").textContent = String(r.bot);

      diceBusy = false;
      $("dice-roll").disabled = false;
      app.stars = r.stars;
      recordBet("Кости", bet, r.result === "win" ? r.win : 0, r.you + ":" + r.bot);
      renderHud();
      playSfx(r.result === "win" ? "win" : "loss");
      $("dice-out").textContent = "Ты: " + r.you + " · Соперник: " + r.bot + " → " +
        (r.result === "win" ? ("+" + r.win + " ⭐") : ("−" + bet + " ⭐"));
    }
    requestAnimationFrame(stepDice);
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
        playSfx("win");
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
        playSfx("tap");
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
      playSfx("win");
      toast(r.sent ? "Подарок отправлен в Telegram" : "Заявка создана");
    } else {
      playSfx("loss");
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
  renderMyBets();
  drawWheelCanvas(0);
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
        '                                self._reply(200, b\'{"ok": true, "dedup": true}\')\n'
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
        '                            self._reply(200, b\'{"ok": true, "dedup": true}\')\n'
        "                            return"
    )
    src = src.replace(nested_dedup, single_dedup)

    src = src.replace(
        'for r in (base, os.getcwd(), "/app", os.path.dirname(base), "/data"):',
        'for r in (base, os.getcwd(), "/app", os.path.dirname(base)):',
    )

    if "CRASH_EPOCHS_FILE" not in src:
        src = src.replace(
            "CRASH_SECRET = _get_crash_secret()\n",
            "CRASH_SECRET = _get_crash_secret()\n" + CRASH_EPOCHS_BLOCK + "\n",
            1,
        )
        src = re.sub(
            r"def cr_mult_of\(idx\):[\s\S]*?    return res",
            NEW_CR_MULT_AND_PROOF,
            src,
            count=1,
        )
        src = re.sub(
            r"def cr_proof_of\(idx\):[\s\S]*?\n(?=\S)",
            NEW_CR_PROOF_FN + "\n\n",
            src,
            count=1,
        )
        src = src.replace(
            '            elif self.path.startswith("/api/crash/state"):',
            ROTATE_ROUTE_SNIPPET,
            1,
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
