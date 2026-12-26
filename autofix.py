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

CLEAN_CRASH_MARKER = 'id="m-clean-crash-v8"'
CLEAN_CRASH_BLOCK = """<style id="m-clean-crash-v8">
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
#m316-chips-bar > button {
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
  height: 36vh !important;
  min-height: 235px !important;
  border-radius: 22px !important;
  border: 1px solid rgba(148, 163, 184, 0.24) !important;
  background: #070d1d !important;
  overflow: hidden !important;
}
#cr-mult {
  display: block !important;
  opacity: 1 !important;
  top: 10% !important;
  font-size: 46px !important;
  font-weight: 900 !important;
  font-variant-numeric: tabular-nums !important;
  z-index: 4 !important;
}
#cr-win {
  display: block !important;
  top: calc(10% + 52px) !important;
  bottom: auto !important;
  font-size: 13px !important;
  font-weight: 800 !important;
  color: #86efac !important;
  z-index: 4 !important;
}
#cr-timerline {
  display: flex !important;
  align-items: center !important;
  gap: 10px !important;
  width: 100% !important;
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
}
#cr-pre {
  margin-top: 2px !important;
  margin-bottom: 2px !important;
}
.fly-star {
  display: none !important;
}
#crash-screen ~ #toast {
  top: auto !important;
  bottom: calc(78px + env(safe-area-inset-bottom)) !important;
  padding: 7px 14px !important;
  font-size: 12px !important;
  opacity: 0.94 !important;
  pointer-events: none !important;
}
#cr-mult {
  top: 6% !important;
  font-size: 42px !important;
}
#cr-win {
  top: calc(6% + 46px) !important;
}
#cr179-mood {
  display: none !important;
}
</style>
<script id="m-clean-crash-v6-js">
(function () {
  "use strict";
  if (window.__mCleanCrashV6) return;
  window.__mCleanCrashV6 = 1;

  function syncHidden() {
    if (document.body) {
      document.body.classList.toggle("m-tab-hidden", !!document.hidden);
    }
  }
  document.addEventListener("visibilitychange", syncHidden, { passive: true });
  syncHidden();

  function chipColors(val) {
    if (val < 2) return { fg: "#38bdf8", bg: "rgba(14, 116, 144, 0.28)", bd: "rgba(56, 189, 248, 0.42)" };
    if (val < 5) return { fg: "#4ade80", bg: "rgba(21, 128, 61, 0.28)", bd: "rgba(74, 222, 128, 0.42)" };
    if (val < 10) return { fg: "#fb923c", bg: "rgba(194, 65, 12, 0.28)", bd: "rgba(251, 146, 60, 0.42)" };
    return { fg: "#facc15", bg: "rgba(161, 98, 7, 0.30)", bd: "rgba(250, 204, 21, 0.46)" };
  }

  var lastHistSig = "";
  window.renderChips = function (arr) {
    var box = document.getElementById("cr-chips");
    if (!box || !Array.isArray(arr)) return;
    var clean = [];
    for (var i = 0; i < arr.length && clean.length < 20; i++) {
      var n = Math.max(1.0, Math.round((Number(arr[i]) || 1.0) * 100) / 100);
      clean.push(n);
    }
    var sig = clean.map(function (x) { return x.toFixed(2); }).join("|");
    if (sig === lastHistSig && box.children.length > 0) return;
    lastHistSig = sig;
    box.innerHTML = clean.map(function (v, idx) {
      var c = chipColors(v);
      return (
        '<span class="cr-chip' + (idx === 0 ? " hot" : "") + '" ' +
        'style="color:' + c.fg + ';background:' + c.bg + ';border:1px solid ' + c.bd + '">' +
        v.toFixed(2) + "x</span>"
      );
    }).join("");
  };

  function placePreBelowChips() {
    var chips = document.getElementById("cr-chips");
    var pre = document.getElementById("cr-pre");
    if (!chips || !pre || !chips.parentNode) return;
    if (chips.compareDocumentPosition(pre) & Node.DOCUMENT_POSITION_PRECEDING) {
      chips.parentNode.insertBefore(pre, chips.nextSibling);
    }
  }

  var origTriggerBoom = window.triggerBoom;
  window.triggerBoom = function (x, roundIdx, px, py) {
    var exact = Number(x || 1.01);
    if (typeof crSched !== "undefined" && Array.isArray(crSched) && roundIdx != null) {
      for (var i = 0; i < crSched.length; i++) {
        var sm = Number(crSched[i].mult);
        if (Number(crSched[i].idx) === Number(roundIdx) && sm >= 1.0 && sm < 25.0) {
          exact = sm;
          break;
        }
      }
    }
    if (exact >= 25.0 && typeof crMult !== "undefined" && Number(crMult) >= 1.0 && Number(crMult) < 25.0) {
      exact = Number(crMult);
    }
    exact = Math.round(exact * 100) / 100;
    if (typeof origTriggerBoom === "function") {
      return origTriggerBoom.call(this, exact, roundIdx, px, py);
    }
  };

  window.drawCrash = function () {
    var c = (typeof cctx !== "undefined") ? cctx : null;
    if (!c) return;
    placePreBelowChips();

    var wrap = document.getElementById("cr-cvwrap");
    var w = (wrap && wrap.clientWidth) || (typeof cW !== "undefined" && cW) || 340;
    var h = (wrap && wrap.clientHeight) || (typeof cH !== "undefined" && cH) || 240;
    var boomed = (typeof crBoomAnim !== "undefined" && crBoomAnim > 0);
    var flying = (typeof crPhase !== "undefined" && crPhase === "fly" && !boomed);
    var mVal = Math.max(1.0, Number(boomed ? crBoomX : (flying ? crMult : 1.0)) || 1.0);

    c.clearRect(0, 0, w, h);
    var bg = c.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, "#081024");
    bg.addColorStop(1, "#0e1d3d");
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

    var prog = (flying || boomed) ? Math.min(1, Math.log(Math.max(1.0, mVal)) / Math.log(25)) : 0;
    var ratioY = (flying || boomed) ? Math.min(0.62, Math.max(0, (mVal - 1) / (topScale - 1))) : 0;
    var sx = padL + 4;
    var sy = gy2;
    var ex = sx + (gx2 - sx - 18) * (0.04 + 0.92 * prog);
    var ey = gy2 - (gy2 - padT) * ratioY;
    var cx = sx + (ex - sx) * 0.6;
    var cy = sy - (sy - ey) * 0.12;
    var lineCol = boomed ? "#fb7185" : chipColors(mVal).fg;

    window.crRocketX = ex;
    window.crRocketY = ey;

    if (flying || boomed) {
      var fill = c.createLinearGradient(0, ey, 0, sy);
      fill.addColorStop(0, boomed ? "rgba(251, 113, 133, 0.25)" : "rgba(56, 189, 248, 0.25)");
      fill.addColorStop(1, "rgba(8, 16, 36, 0)");
      c.fillStyle = fill;
      c.beginPath();
      c.moveTo(sx, sy);
      c.quadraticCurveTo(cx, cy, ex, ey);
      c.lineTo(ex, sy);
      c.closePath();
      c.fill();

      c.strokeStyle = lineCol;
      c.lineWidth = 3.5;
      c.lineCap = "round";
      c.beginPath();
      c.moveTo(sx, sy);
      c.quadraticCurveTo(cx, cy, ex, ey);
      c.stroke();
    }

    if (flying) {
      var ang = Math.atan2(ey - cy, ex - cx);
      c.save();
      c.translate(ex, ey);
      c.rotate(ang);
      c.fillStyle = "#f8fafc";
      c.beginPath();
      c.moveTo(16, 0);
      c.quadraticCurveTo(2, -8, -12, -5);
      c.lineTo(-12, 5);
      c.quadraticCurveTo(2, 8, 16, 0);
      c.closePath();
      c.fill();
      c.fillStyle = "#fb7185";
      c.beginPath();
      c.moveTo(-6, -5);
      c.lineTo(-14, -12);
      c.lineTo(-12, -3);
      c.closePath();
      c.fill();
      c.beginPath();
      c.moveTo(-6, 5);
      c.lineTo(-14, 12);
      c.lineTo(-12, 3);
      c.closePath();
      c.fill();
      c.restore();
    }

    var mEl = document.getElementById("cr-mult");
    if (mEl) {
      mEl.style.setProperty("color", boomed ? "#fb7185" : (flying ? lineCol : "#f8fafc"), "important");
      if (boomed) {
        mEl.textContent = mVal.toFixed(2) + "x";
      } else if (flying) {
        mEl.textContent = mVal.toFixed(2) + "x";
      }
    }
  };
})();
</script>
"""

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
    scripts = re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", html_text, flags=re.IGNORECASE)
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
                errors.append(f"JS-ошибка в <script> #{i}: {' '.join(first_line)}")
    if not errors:
        return [f"синтаксис всех <script>-блоков проверен ({len(scripts)} шт., OK)"]
    return errors

def fix_index(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    original = text
    notes: list[str] = []

    removed = 0
    for pkg in CONFLICT_CRASH_PKGS:
        pat = re.compile(
            rf"<!--\s*=+\s*ПАКЕТ\s+{pkg}\b[\s\S]*?<!--\s*=+\s*/ПАКЕТ\s+{pkg}\s*=+\s*-->\s*",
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
        notes.append("установлен чистый единый движок Краша m-clean-crash-v6")

    opens = len(re.findall(r"<script\b", text, flags=re.IGNORECASE))
    closes = len(re.findall(r"<" + SLASH + r"script>", text, flags=re.IGNORECASE))
    if opens != closes:
        notes.append(f"ВНИМАНИЕ: не совпадает число <script> ({opens}) и закрывающих тегов ({closes})")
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
