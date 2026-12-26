import py_compile
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

BLUR_RULE = """/* Точечное матовое размытие поверх снятого глобального запрета #m-clean-crash-v10 */
body.m260-on #m260-topbar {
  backdrop-filter: blur(16px) saturate(140%) !important;
  -webkit-backdrop-filter: blur(16px) saturate(140%) !important;
}

body.m260-on #m260-tabbar {
  backdrop-filter: blur(18px) saturate(150%) !important;
  -webkit-backdrop-filter: blur(18px) saturate(150%) !important;
}

body.m260-on #bet-modal,
body.m260-on #ar-res,
body.m260-on #u2-win,
body.m260-on #m275-case-modal,
body.m260-on [id$="-sheet"],
body.m260-on .m260-game-card,
body.m260-on .m260-link-row,
body.m260-on .m-qwrap,
body.m260-on .m-ach,
body.m260-on .inv-card,
body.m260-on .ps-card,
body.m260-on .m-hitem {
  backdrop-filter: blur(12px) saturate(130%) !important;
  -webkit-backdrop-filter: blur(12px) saturate(130%) !important;
}
"""

MAINT_HTML = """<!-- ===== ПАКЕТ 326 · ЭКРАН ОБНОВЛЕНИЯ БОТА (/update) ===== -->
<style id="m326-maint-style">
#m326-maint {
  position: fixed;
  inset: 0;
  z-index: 9999999;
  display: none;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: rgba(6, 11, 24, 0.88);
  backdrop-filter: blur(16px) saturate(140%);
  -webkit-backdrop-filter: blur(16px) saturate(140%);
}
#m326-maint.on {
  display: flex;
}
#m326-maint-card {
  width: 100%;
  max-width: 340px;
  border-radius: 24px;
  padding: 24px 20px;
  text-align: center;
  background: linear-gradient(165deg, rgba(22, 34, 74, 0.94), rgba(10, 17, 36, 0.96));
  border: 1px solid rgba(125, 211, 252, 0.34);
  box-shadow: 0 18px 48px rgba(0, 0, 0, 0.55);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}
#m326-maint-ico {
  font-size: 46px;
}
#m326-maint-ttl {
  font-size: 20px;
  font-weight: 900;
  color: #f8fafc;
}
#m326-maint-msg {
  font-size: 13.5px;
  font-weight: 600;
  line-height: 1.45;
  color: #bae6fd;
  white-space: pre-wrap;
  word-break: break-word;
}
#m326-maint-retry {
  margin-top: 6px;
  width: 100%;
  min-height: 42px;
  border-radius: 99px;
  border: none;
  background: linear-gradient(125deg, #6ee7b7, #7dd3fc 55%, #c4b5fd);
  color: #06131f;
  font-size: 13.5px;
  font-weight: 900;
}
</style>
<script>
(function () {
  "use strict";
  if (window.__p326Maint) return;
  window.__p326Maint = 1;

  var ADMIN = (typeof ADMIN_ID !== "undefined" && ADMIN_ID) ? String(ADMIN_ID) : "8834515141";

  function isOwner() {
    try {
      if (typeof myUid === "function" && String(myUid()) === ADMIN) return true;
      var u = window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.initDataUnsafe && window.Telegram.WebApp.initDataUnsafe.user;
      return !!(u && String(u.id) === ADMIN);
    } catch (e) {
      return false;
    }
  }

  function ensureOverlay() {
    var el = document.getElementById("m326-maint");
    if (el) return el;
    el = document.createElement("div");
    el.id = "m326-maint";
    el.innerHTML =
      '<div id="m326-maint-card">' +
        '<div id="m326-maint-ico">🛠️</div>' +
        '<div id="m326-maint-ttl">Бот обновляется</div>' +
        '<div id="m326-maint-msg">Скоро вернёмся — добавляем улучшения.</div>' +
        '<button type="button" id="m326-maint-retry">Проверить снова</button>' +
      '</div>';
    document.body.appendChild(el);
    document.getElementById("m326-maint-retry").addEventListener("click", checkStatus);
    return el;
  }

  function checkStatus() {
    var base = (typeof API !== "undefined" && API) ? API : location.origin;
    fetch(base + "/api/maintenance?t=" + Date.now(), { cache: "no-store" })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        var el = ensureOverlay();
        var show = !!(d && d.ok && d.active && !isOwner());
        el.classList.toggle("on", show);
        if (show) {
          var msg = document.getElementById("m326-maint-msg");
          if (msg) {
            msg.textContent = d.message || "Скоро вернёмся — добавляем улучшения.";
          }
        }
      })
      .catch(function () {});
  }

  checkStatus();
  setInterval(checkStatus, 4000);
})();
</script>
<!-- ===== /ПАКЕТ 326 ===== -->
"""

BOT_MAINT_BLOCK = '''# ===== M326 MAINTENANCE MODE =====
import json as _m326_json
from pathlib import Path as _M326Path

_M326_FILE = _M326Path("/data/maintenance.json") if _M326Path("/data").is_dir() else _M326Path(__file__).resolve().parent / "maintenance.json"
_M326_ADMIN = "8834515141"
_M326_DEFAULT_MSG = "Идёт обновление бота — скоро вернёмся ✨"


def _m326_read_state() -> dict:
    try:
        if _M326_FILE.is_file():
            data = _m326_json.loads(_M326_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return {
                    "active": bool(data.get("active", False)),
                    "message": str(data.get("message") or _M326_DEFAULT_MSG),
                }
    except Exception:
        pass
    return {"active": False, "message": _M326_DEFAULT_MSG}


def _m326_write_state(active: bool, message: str = "") -> dict:
    payload = {
        "active": bool(active),
        "message": (message or "").strip() or _M326_DEFAULT_MSG,
    }
    try:
        _M326_FILE.parent.mkdir(parents=True, exist_ok=True)
        _M326_FILE.write_text(_m326_json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass
    return payload
# ===== /M326 MAINTENANCE MODE =====
'''

BOT_HANDLER_BLOCK = '''# ===== M326 UPDATE COMMAND =====
@bot.message_handler(commands=["update"])
def _m326_cmd_update(message):
    uid = str(getattr(getattr(message, "from_user", None), "id", ""))
    if uid != _M326_ADMIN:
        return
    raw = (getattr(message, "text", None) or "").strip()
    parts = raw.split(None, 1)
    arg = parts[1].strip() if len(parts) > 1 else ""
    if arg.lower() in ("off", "stop", "0", "выкл", "стоп"):
        _m326_write_state(False, _M326_DEFAULT_MSG)
        bot.reply_to(message, "✅ Режим обновления выключен — бот снова открыт для всех.")
        return
    st = _m326_write_state(True, arg or _M326_DEFAULT_MSG)
    bot.reply_to(
        message,
        "🛠️ Экран обновления включён для игроков:\\n" + st["message"] + "\\n\\nВыключить: /update off",
    )
# ===== /M326 UPDATE COMMAND =====
'''

BOT_ROUTE_SNIPPET = '''        if self.path.split("?", 1)[0] == "/api/maintenance":
            st = _m326_read_state()
            raw = _m326_json.dumps({"ok": True, "active": st["active"], "message": st["message"]}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
'''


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


def enable_glass_blur(html_text: str) -> str:
    updated, removed = re.subn(
        r"(<style id=\"m-clean-crash-v10\">\s*)\*,\s*\*::before,\s*\*::after\s*\{[^}]*backdrop-filter:\s*none\s*!important;[^}]*\}\s*",
        r"\1",
        html_text,
        count=1,
        flags=re.IGNORECASE,
    )
    print(f"Глобальный запрет в #m-clean-crash-v10: {'снят' if removed else 'уже снят'}")

    updated = re.sub(
        r"/\* Точечное матовое размытие поверх снятого глобального запрета #m-clean-crash-v10 \*/[\s\S]*?(?=</style>)",
        "",
        updated,
        count=1,
    )
    style_match = re.search(r"(<style id=\"m325-live-style\">[\s\S]*?)(</style>)", updated)
    if not style_match:
        raise RuntimeError("Не найден блок #m325-live-style в index.html")
    updated = (
        updated[: style_match.start(2)]
        + "\n"
        + BLUR_RULE
        + updated[style_match.start(2) :]
    )
    updated = re.sub(
        r"<!-- ===== ПАКЕТ 326[\s\S]*?<!-- ===== /ПАКЕТ 326 ===== -->\s*",
        "",
        updated,
    )
    if "</body>" not in updated:
        raise RuntimeError("Не найден тег </body> в index.html")
    return updated.replace("</body>", MAINT_HTML + "</body>", 1)


def patch_bot(path: Path) -> None:
    if not path.is_file():
        print("bot.py не найден — пропущен")
        return
    src = path.read_text(encoding="utf-8")
    src = src.replace(
        "        if calc != given_hash:\n            return None",
        "        if not hmac.compare_digest(calc, given_hash):\n            return None",
    )
    src = re.sub(r"# ===== M326 MAINTENANCE MODE =====[\s\S]*?# ===== /M326 MAINTENANCE MODE =====\s*", "", src)
    src = re.sub(r"# ===== M326 UPDATE COMMAND =====[\s\S]*?# ===== /M326 UPDATE COMMAND =====\s*", "", src)
    src = src.replace(BOT_ROUTE_SNIPPET, "")

    src = BOT_MAINT_BLOCK + "\n" + src

    if "/api/leaderboard" in src and "def do_GET(" in src:
        src = re.sub(
            r"(def do_GET\s*\(\s*self\s*\)\s*:\s*\n)",
            lambda m: m.group(1) + BOT_ROUTE_SNIPPET,
            src,
            count=1,
        )
        print("bot.py: маршрут GET /api/maintenance добавлен")
    else:
        print("bot.py: не найден def do_GET(self) — проверь роутинг /api/maintenance")

    if "@bot.message_handler" in src:
        src = re.sub(
            r"(@bot\.message_handler\b)",
            lambda m: BOT_HANDLER_BLOCK + "\n" + m.group(1),
            src,
            count=1,
        )
        print("bot.py: команда /update добавлена")
    else:
        print("bot.py: не найден @bot.message_handler — добавь _m326_cmd_update вручную")

    path.write_text(src, encoding="utf-8")
    py_compile.compile(str(path), doraise=True)
    print("bot.py: синтаксис и HMAC OK")


def main() -> None:
    root = Path(__file__).resolve().parent
    idx = root / "index.html"
    text = idx.read_text(encoding="utf-8")
    if "m260-shell" not in text:
        raise RuntimeError("В index.html отсутствует #m260-shell — исходная оболочка не тронута.")

    text = enable_glass_blur(text)
    verify_js(text)
    idx.write_text(text, encoding="utf-8")
    print(f"index.html обновлён: матовое размытие + экран /update ({len(text)} байт)")
    patch_bot(root / "bot.py")


if __name__ == "__main__":
    main()
