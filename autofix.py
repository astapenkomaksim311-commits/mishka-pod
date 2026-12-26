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

OLD_GUARD_RE = re.compile(
    r'<style id="m-perf-guard-v\d+">[\s\S]*?</script>\s*',
    flags=re.IGNORECASE,
)

PERF_GUARD_MARKER = 'id="m-perf-guard-v4"'
PERF_GUARD_BLOCK = """<style id="m-perf-guard-v4">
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
.m-live-row::-webkit-scrollbar {
  display: none;
}
</style>
<script id="m-perf-guard-v4-js">
(function () {
  "use strict";
  if (window.__mPerfGuardV4) return;
  window.__mPerfGuardV4 = 1;

  function syncHiddenState() {
    if (!document.body) return;
    document.body.classList.toggle("m-tab-hidden", !!document.hidden);
  }
  document.addEventListener("visibilitychange", syncHiddenState, { passive: true });
  syncHiddenState();

  var chipDesc = Object.getOwnPropertyDescriptor(Element.prototype, "innerHTML");
  if (chipDesc && chipDesc.set && chipDesc.get) {
    Object.defineProperty(Element.prototype, "innerHTML", {
      configurable: true,
      get: function () {
        return chipDesc.get.call(this);
      },
      set: function (val) {
        if (this && this.id === "cr-chips") {
          var next = String(val || "");
          if (this.__lastChipsHtml === next) return;
          this.__lastChipsHtml = next;
        }
        return chipDesc.set.call(this, val);
      }
    });
  }

  function normalizeLiveStrip() {
    var nodes = document.querySelectorAll("div, span");
    var liveLabel = null;
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (el.children.length === 0 && (el.textContent || "").trim() === "LIVE") {
        liveLabel = el;
        break;
      }
    }
    if (!liveLabel) return;

    var badge = liveLabel.parentElement;
    var outer = badge && badge.parentElement;
    if (!outer) return;

    badge.style.flexShrink = "0";
    outer.style.display = "flex";
    outer.style.alignItems = "center";
    outer.style.gap = "8px";
    outer.style.overflow = "visible";

    var track = badge.nextElementSibling;
    if (!track) return;
    track.classList.add("m-live-row");
    track.style.display = "flex";
    track.style.flex = "1 1 auto";
    track.style.minWidth = "0";
    track.style.gap = "8px";
    track.style.overflowX = "auto";
    track.style.overflowY = "hidden";
    track.style.webkitOverflowScrolling = "touch";
    track.style.scrollbarWidth = "none";
    track.style.paddingRight = "18px";
    track.style.webkitMaskImage = "linear-gradient(90deg, #000 0%, #000 84%, transparent 100%)";
    track.style.maskImage = "linear-gradient(90deg, #000 0%, #000 84%, transparent 100%)";

    for (var j = 0; j < track.children.length; j++) {
      track.children[j].style.flexShrink = "0";
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", normalizeLiveStrip, { once: true });
  } else {
    normalizeLiveStrip();
  }
  setTimeout(normalizeLiveStrip, 800);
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
        (
            "lastChipPaint >= 90",
            "lastChipPaint >= 350",
            "снижена частота перерисовки фишек Краша (90 -> 350 мс)",
        ),
        (
            "lastChipPaint314 >= 90",
            "lastChipPaint314 >= 350",
            "снижена частота перерисовки фишек Краша 314 (90 -> 350 мс)",
        ),
    ]

    for old, new, label in replacements:
        count = text.count(old)
        if count:
            text = text.replace(old, new)
            notes.append(f"{label} ({count} шт.)")

    if PERF_GUARD_MARKER not in text and "</body>" in text:
        text = OLD_GUARD_RE.sub("", text)
        text = text.replace("</body>", PERF_GUARD_BLOCK + "</body>", 1)
        notes.append("установлен блок m-perf-guard-v4 (FPS + скролл ленты LIVE)")

    opens = len(re.findall(r"<script\b", text, flags=re.IGNORECASE))
    closes = len(re.findall(r"</script>", text, flags=re.IGNORECASE))
    if opens != closes:
        notes.append(f"ВНИМАНИЕ: не совпадает число <script> ({opens}) и </script> ({closes})")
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

    old_reset = (
        "    if _ch:\n"
        "        save_json(PROMOS_FILE, PROMOS)\n"
        '        reset = load_json(RESET_FILE, {"zeroed2": False})\n'
        '        if not reset.get("zeroed2"):\n'
        "            for p in PLAYERS.values():\n"
        '                p["best"] = 0\n'
        '                p["seasonPts"] = 0\n'
        "        save_players()\n"
        '        save_json(RESET_FILE, {"zeroed2": True})\n'
        '        print("records reset to 0 for all players")'
    )
    new_reset = (
        "    if _ch:\n"
        "        save_json(PROMOS_FILE, PROMOS)\n"
        '    reset = load_json(RESET_FILE, {"zeroed2": False})\n'
        '    if not reset.get("zeroed2"):\n'
        "        for p in PLAYERS.values():\n"
        '            p["best"] = 0\n'
        '            p["seasonPts"] = 0\n'
        "        save_players()\n"
        '        save_json(RESET_FILE, {"zeroed2": True})\n'
        '        print("records reset to 0 for all players")'
    )
    if old_reset in text:
        text = text.replace(old_reset, new_reset, 1)
        notes.append("исправлен отступ одноразового сброса RESET_FILE в load_all()")

    dup_post_giftanim = (
        '            elif self.path.startswith("/api/giftanim"):\n'
        "                try:\n"
        '                    q_str = self.path.split("?", 1)[1] if "?" in self.path else ""\n'
        '                    gid = dict(parse_qsl(q_str)).get("g", "")\n'
        "                except Exception:\n"
        '                    gid = ""\n'
        "                anim_bytes = get_gift_anim_bytes(gid)\n"
        "                if not anim_bytes:\n"
        '                    self._reply(404, b\'{"ok": false, "error": "not_found"}\')\n'
        "                    return\n"
        "                self.send_response(200)\n"
        '                self.send_header("Content-Type", "application/json; charset=utf-8")\n'
        '                self.send_header("Cache-Control", "public, max-age=86400")\n'
        '                self.send_header("Access-Control-Allow-Origin", "*")\n'
        '                self.send_header("Content-Length", str(len(anim_bytes)))\n'
        '                self.send_header("Connection", "close")\n'
        "                self.end_headers()\n"
        "                try:\n"
        "                    self.wfile.write(anim_bytes)\n"
        "                except Exception:\n"
        "                    pass\n"
        "                return\n\n"
    )
    if dup_post_giftanim in text:
        text = text.replace(dup_post_giftanim, "", 1)
        notes.append("удалён дублирующийся обработчик /api/giftanim из do_POST")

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
