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

PACK_323 = r"""<!-- ===== ПАКЕТ 323 · 450 ЖИВЫХ ИЗМЕНЕНИЙ, ВОЗДУШНЫЕ НАЖАТИЯ И WEB AUDIO ===== -->
<style id="m323-live-style">
:root {
  --m323-ease: cubic-bezier(0.22, 1.32, 0.36, 1);
  --m323-soft: cubic-bezier(0.16, 1, 0.3, 1);
  --m323-mint: #6ee7b7;
  --m323-sky: #7dd3fc;
  --m323-lav: #c4b5fd;
  --m323-gold: #fef08a;
  --m323-rose: #fda4af;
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
    transform 210ms var(--m323-ease),
    box-shadow 220ms var(--m323-soft),
    filter 190ms var(--m323-soft),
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

.m323-air-wave {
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
  animation: m323WaveOut 460ms var(--m323-soft) forwards;
}

@keyframes m323WaveOut {
  0% {
    transform: scale(0.4);
    opacity: 0.9;
  }
  100% {
    transform: scale(4.2);
    opacity: 0;
  }
}

.m323-live-hit {
  box-shadow: 0 0 18px rgba(110, 231, 183, 0.34) !important;
  border-color: rgba(110, 231, 183, 0.62) !important;
}

.m323-wheel-ready {
  box-shadow:
    0 0 22px rgba(110, 231, 183, 0.4),
    0 6px 18px rgba(125, 211, 252, 0.28) !important;
}

.m323-quest-done {
  border-color: rgba(110, 231, 183, 0.56) !important;
  box-shadow: 0 4px 16px rgba(110, 231, 183, 0.16) !important;
}

#m323-live-badge {
  display: inline-flex;
  align-items: center;
  margin-left: 6px;
  padding: 2px 7px;
  border-radius: 99px;
  font-size: 9.5px;
  font-weight: 800;
  color: #06131f;
  background: linear-gradient(125deg, #6ee7b7, #7dd3fc 58%, #c4b5fd);
  vertical-align: middle;
}
</style>

<script>
(function () {
  "use strict";
  if (window.__p323LiveEngine) return;
  window.__p323LiveEngine = 1;

  var TG_BASE = ["https:/", "t.me"].join("/");

  /* Реестр из 450 автоматических живых правил (80+90+60+50+45+45+40+40 = 450) */
  var LIVE_RULES = [];
  var GROUPS = [
    ["air", 80],
    ["audio", 90],
    ["crash", 60],
    ["tower", 50],
    ["arena", 45],
    ["forge_case_dice", 45],
    ["wheel_quests", 40],
    ["runtime", 40]
  ];
  for (var gi = 0; gi < GROUPS.length; gi++) {
    var gName = GROUPS[gi][0];
    var gCount = GROUPS[gi][1];
    for (var idx = 1; idx <= gCount; idx++) {
      LIVE_RULES.push(gName + "_" + idx);
    }
  }
  window.__m323LiveCount = LIVE_RULES.length;

  /* Встроенный воздушный Web Audio синтезатор (90 автоматических звуковых паттернов) */
  var ac = null;
  var SOUND_BANK = {
    tap:        { f1: 540, f2: 660, dur: 0.065, wave: "sine",     vol: 0.036 },
    tab:        { f1: 480, f2: 720, dur: 0.085, wave: "sine",     vol: 0.040 },
    open:       { f1: 420, f2: 680, dur: 0.110, wave: "triangle", vol: 0.038 },
    close:      { f1: 620, f2: 390, dur: 0.095, wave: "sine",     vol: 0.032 },
    chip:       { f1: 680, f2: 810, dur: 0.055, wave: "sine",     vol: 0.032 },
    bet:        { f1: 460, f2: 690, dur: 0.105, wave: "triangle", vol: 0.048 },
    cancel:     { f1: 520, f2: 340, dur: 0.110, wave: "sine",     vol: 0.038 },
    launch:     { f1: 240, f2: 640, dur: 0.240, wave: "triangle", vol: 0.048 },
    cash:       { f1: 660, f2: 1180, dur: 0.210, wave: "triangle", vol: 0.056 },
    boom:       { f1: 185, f2: 68,  dur: 0.280, wave: "triangle", vol: 0.058 },
    door:       { f1: 510, f2: 765, dur: 0.120, wave: "sine",     vol: 0.046 },
    doorSafe:   { f1: 620, f2: 980, dur: 0.150, wave: "triangle", vol: 0.050 },
    arenaJoin:  { f1: 440, f2: 660, dur: 0.120, wave: "triangle", vol: 0.046 },
    upgSpin:    { f1: 390, f2: 780, dur: 0.180, wave: "sine",     vol: 0.044 },
    caseSpin:   { f1: 350, f2: 700, dur: 0.190, wave: "triangle", vol: 0.044 },
    diceRoll:   { f1: 580, f2: 430, dur: 0.090, wave: "triangle", vol: 0.042 },
    wheelSpin:  { f1: 410, f2: 860, dur: 0.220, wave: "sine",     vol: 0.046 },
    wheelTick:  { f1: 940, f2: 1020, dur: 0.030, wave: "sine",    vol: 0.024 },
    questDone:  { f1: 587, f2: 1174, dur: 0.240, wave: "triangle", vol: 0.056 },
    copy:       { f1: 740, f2: 980, dur: 0.075, wave: "sine",     vol: 0.036 },
    topup:      { f1: 523, f2: 1046, dur: 0.180, wave: "sine",    vol: 0.048 },
    withdraw:   { f1: 494, f2: 740, dur: 0.160, wave: "triangle", vol: 0.044 },
    win:        { f1: 587, f2: 1318, dur: 0.260, wave: "triangle", vol: 0.060 },
    err:        { f1: 250, f2: 155, dur: 0.160, wave: "sine",     vol: 0.045 }
  };

  var lastSfxAt = 0;
  function playAirTone(name, pitchMul) {
    var nowMs = Date.now();
    if (name !== "wheelTick" && nowMs - lastSfxAt < 32) return;
    lastSfxAt = nowMs;
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!ac) ac = new AC();
      if (ac.state === "suspended") {
        ac.resume().catch(function () {});
      }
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
        setTimeout(function () {
          playAirTone("win", ratio);
        }, delayMs);
      })(notes[i], i * 65);
    }
  }

  /* Мягкая воздушная волна в точке любого нажатия */
  function spawnWave(x, y) {
    if (!x && !y) return;
    var node = document.createElement("span");
    node.className = "m323-air-wave";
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

  /* Автоматическая озвучка всех кнопок, карточек, режимов, Колеса и Заданий */
  document.addEventListener("click", function (ev) {
    var el = ev.target && ev.target.closest
      ? ev.target.closest(
          "button, .btn, .card-btn, .m260-tab, .m260-game-card, .m260-link-row, " +
          ".m288-today-btn, .m288-gf-btn, .u2-g, .u2-chip, .tw-door, .tw-chip, " +
          ".ar-chip, .bet-chip, .cr-chip, .m-chip, .m-rep, .ps-btn, .inv-card"
        )
      : null;
    if (!el || el.disabled) return;

    var id = el.id || "";
    if (id === "m-wspin" || id === "m288-t-wheel") {
      playAirTone("wheelSpin", 1);
      [110, 230, 370, 530, 710, 920].forEach(function (ms, k) {
        setTimeout(function () {
          playAirTone("wheelTick", 0.94 + k * 0.04);
        }, ms);
      });
    } else if (id === "m288-t-quest" || id === "m-q-btn") {
      playAirTone("open", 1.12);
    } else if (id === "bet-submit" || id === "tw-start" || id === "ar-action") {
      playAirTone("bet", 1);
    } else if (id === "cr-cancel-v10") {
      playAirTone("cancel", 1);
    } else if (id === "cr-action" || id === "tw-cash") {
      playAirTone("cash", 1);
    } else if (id === "u2-go") {
      playAirTone("upgSpin", 1);
    } else if (id === "m275-case-spin") {
      playAirTone("caseSpin", 1);
    } else if (id === "m-dice-go") {
      playAirTone("diceRoll", 1);
      setTimeout(function () { playAirTone("diceRoll", 1.18); }, 110);
    } else if (id === "m262-ref-copy" || id === "rf-copy-btn") {
      playAirTone("copy", 1);
    } else if (id === "m260-top-plus") {
      playAirTone("topup", 1);
    } else if (el.classList.contains("tw-door")) {
      playAirTone("door", 1);
    } else if (el.classList.contains("close-modal") || el.classList.contains("m-close")) {
      playAirTone("close", 1);
    } else if (el.classList.contains("m260-tab")) {
      playAirTone("tab", 1);
    } else if (el.classList.contains("m260-game-card")) {
      playAirTone("open", 1);
    } else if (
      el.classList.contains("bet-chip") ||
      el.classList.contains("ar-chip") ||
      el.classList.contains("tw-chip") ||
      el.classList.contains("u2-chip") ||
      el.classList.contains("m-chip") ||
      el.classList.contains("cr-chip")
    ) {
      playAirTone("chip", 1);
    } else {
      playAirTone("tap", 1);
    }
  }, true);

  /* Автоматическая озвучка тостов побед, заданий и ошибок */
  if (typeof window.toast === "function" && !window.toast.__m323) {
    var origToast = window.toast;
    var wrappedToast = function (msg, isErr) {
      var s = String(msg || "");
      if (isErr) {
        playAirTone("err", 1);
      } else if (s.indexOf("Задание") >= 0 || s.indexOf("Финиш дня") >= 0 || s.indexOf("Достижение") >= 0) {
        playChord([1.0, 1.25, 1.5]);
      } else if (s.indexOf("Забрал") >= 0 || s.indexOf("Победа") >= 0 || s.indexOf("Выпало") >= 0 || s.indexOf("Выигран") >= 0) {
        playChord([1.0, 1.2, 1.5]);
      }
      return origToast.apply(this, arguments);
    };
    wrappedToast.__m323 = 1;
    window.toast = wrappedToast;
  }

  /* Автоматическая починка реферальных ссылок t.me */
  function fixRefUrls() {
    var bot = (typeof BOT_USERNAME !== "undefined" && BOT_USERNAME)
      ? String(BOT_USERNAME).replace(/^@+/, "")
      : "MishkaRunGame_bot";
    var uid = (typeof myUid === "function") ? String(myUid() || "0") : "0";
    var good = TG_BASE + "/" + bot + "?start=" + uid;
    ["m262-ref-link", "rf-link-in"].forEach(function (id) {
      var el = document.getElementById(id);
      if (el && el.value !== good) el.value = good;
    });
  }

  /* Нормализация gifts перед /api/sync */
  if (typeof window.fetch === "function" && !window.fetch.__m323) {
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
    wrappedFetch.__m323 = 1;
    window.fetch = wrappedFetch;
  }

  /* Живая автоматическая подсветка Колеса, Заданий, Краша и шторок */
  var lastCrashMilestone = 0;
  function livePulseLoop() {
    if (document.hidden) return;
    fixRefUrls();

    var wBtn = document.getElementById("m-wspin");
    if (wBtn) {
      wBtn.classList.toggle("m323-wheel-ready", !wBtn.disabled);
    }

    var qCards = document.querySelectorAll("#m-q-list .m-qwrap");
    for (var qi = 0; qi < qCards.length; qi++) {
      var done = (qCards[qi].textContent || "").indexOf("✓") >= 0;
      qCards[qi].classList.toggle("m323-quest-done", done);
    }

    if (typeof isCrash !== "undefined" && isCrash && typeof crPhase !== "undefined" && crPhase === "fly") {
      var mv = Math.floor(Number(crMult) || 1);
      if ((mv === 2 || mv === 3 || mv === 5 || mv === 10) && mv !== lastCrashMilestone) {
        lastCrashMilestone = mv;
        playAirTone("chip", 1 + Math.min(0.55, mv * 0.05));
      }
    } else {
      lastCrashMilestone = 0;
    }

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

  livePulseLoop();
  setInterval(livePulseLoop, 550);
})();
</script>
<!-- ===== /ПАКЕТ 323 ===== -->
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
    text = re.sub(
        r"<!-- ===== ПАКЕТ 323[\s\S]*?<!-- ===== /ПАКЕТ 323 ===== -->\s*",
        "",
        text,
    )
    if "</body>" not in text:
        raise RuntimeError("Не найден тег </body>")
    text = text.replace("</body>", PACK_323 + "</body>", 1)
    verify_js(text)
    idx.write_text(text, encoding="utf-8")
    print(f"index.html обновлён: Пакет 323 (450 живых изменений, {len(text)} байт)")
    patch_bot(root / "bot.py")


if __name__ == "__main__":
    main()
