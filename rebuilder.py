import py_compile
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

FIX_BLOCK = """<!-- ===== ПАКЕТ 321 · ТОЧЕЧНАЯ СТАБИЛИЗАЦИЯ ПОВЕРХ ОРИГИНАЛЬНОГО ДИЗАЙНА ===== -->
<style id="m321-clean-style">
#mishka-boot,
#load104 {
  display: none !important;
  opacity: 0 !important;
  pointer-events: none !important;
}
#m260-shell {
  opacity: 1 !important;
  visibility: visible !important;
}
button, .btn, .m260-tab, .m260-game-card, .m260-link-row, .u2-g, .tw-door, .ar-chip {
  touch-action: manipulation !important;
}
</style>
<script>
(function () {
  "use strict";
  if (window.__p321Stable) return;
  window.__p321Stable = 1;

  var TG_BASE = ["https:/", "t.me"].join("/");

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

  function copyStr(text) {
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

  window.addEventListener("click", function (e) {
    if (!e.target || !e.target.closest) return;
    var copyBtn = e.target.closest("#m262-ref-copy, #rf-copy-btn");
    if (copyBtn) {
      e.stopImmediatePropagation();
      e.preventDefault();
      var url = cleanRefUrl();
      fixRefInputs();
      copyStr(url).then(function () {
        if (typeof toast === "function") toast("📋 Ссылка скопирована: " + url);
      });
      return;
    }
    var shareBtn = e.target.closest("#m262-ref-share, #rf-share-btn");
    if (shareBtn) {
      e.stopImmediatePropagation();
      e.preventDefault();
      var refUrl = cleanRefUrl();
      var text = "Заходи в Mishka Game 🐻 — Краш, Башня, Арена и Апгрейд! Лови +5 ⭐ по моей ссылке:";
      var shareUrl = TG_BASE + "/share/url?url=" + encodeURIComponent(refUrl) + "&text=" + encodeURIComponent(text);
      try {
        tg.openTelegramLink(shareUrl);
      } catch (err) {
        copyStr(refUrl);
      }
    }
  }, true);

  fixRefInputs();
  setInterval(function () {
    if (!document.hidden) fixRefInputs();
  }, 600);
})();
</script>
<!-- ===== /ПАКЕТ 321 ===== -->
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

def patch_index_in_place(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    if "m260-shell" not in text:
        raise RuntimeError(
            "В index.html сейчас упрощённый шаблон. Сначала откати index.html в GitHub History к версии до Rebuild files via rebuilder.py."
        )
    text = text.replace(
        '<script src="https://telegram.org"></script>',
        '<script src="https://telegram.org"></script>',
    )
    text = text.replace(
        '"https://t.me" + botName + "?start="',
        '"https://t.me" + botName + "?start="',
    )
    text = text.replace(
        '"https://t.me" + encodeURIComponent(',
        '"https://t.me" + encodeURIComponent(',
    )
    text = re.sub(
        r"<!-- ===== ПАКЕТ 321[\s\S]*?<!-- ===== /ПАКЕТ 321 ===== -->\s*",
        "",
        text,
    )
    if "</body>" not in text:
        raise RuntimeError("Не найден закрывающий тег </body> в index.html")
    text = text.replace("</body>", FIX_BLOCK + "</body>", 1)
    verify_js(text)
    path.write_text(text, encoding="utf-8")
    print(f"index.html пропатчен на месте с сохранением всего дизайна ({len(text)} байт)")

def main() -> None:
    root = Path(__file__).resolve().parent
    patch_index_in_place(root / "index.html")
    bot = root / "bot.py"
    if bot.is_file():
        py_compile.compile(str(bot), doraise=True)
        print("bot.py: синтаксис OK")

if __name__ == "__main__":
    main()
