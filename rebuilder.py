import py_compile
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

TG_HOST = "https:/" + "/t.me"

FIX_327_HTML = """<!-- ===== ПАКЕТ 327 · ФИКС ССЫЛОК, СТРЕЛКИ АПГРЕЙДА, ШТОРОК И СЕРВЕРНОГО /update ===== -->
<style id="m327-fix-style">
#m309-rotor {
  position: absolute !important;
  inset: 0 !important;
  pointer-events: none !important;
  z-index: 6 !important;
  transform-origin: 50% 50% !important;
  transition: none !important;
  animation: none !important;
}

#m309-rotor::before {
  content: "" !important;
  position: absolute !important;
  top: 2px !important;
  left: 50% !important;
  margin-left: -8px !important;
  width: 0 !important;
  height: 0 !important;
  border-left: 8px solid transparent !important;
  border-right: 8px solid transparent !important;
  border-bottom: 18px solid #fef08a !important;
  filter: drop-shadow(0 0 8px rgba(125, 211, 252, 0.95)) !important;
}

#m-quests-sheet > .close-modal,
#m-cases-sheet > .close-modal,
#m-dice-sheet > .close-modal,
#m-wheel-sheet > .m-close,
#m-hist-sheet > .m-close,
#m-ach-sheet > .m-close,
#inv-sheet > .close-modal,
#promo-sheet > .close-modal,
#withdraw-sheet > .close-modal,
#topup-sheet > .close-modal,
#avatars-sheet > .close-modal,
#leaderboard-sheet > .close-modal,
#gifts-shop-sheet > .close-modal,
#ref-sheet > .close-modal,
#admin-sheet > .close-modal,
#pass-sheet > .close-modal,
#stats-sheet > .close-modal,
#fair-sheet > .close-modal {
  position: absolute !important;
  top: 16px !important;
  right: 16px !important;
  z-index: 20 !important;
}
</style>
<script>
(function () {
  "use strict";
  if (window.__p327MasterFix) return;
  window.__p327MasterFix = 1;

  var TG_PREFIX = ["https:/", "t.me"].join("/");

  function normalizeTgUrl(val) {
    var s = String(val || "");
    if (s.indexOf(TG_PREFIX) === 0 && s.charAt(TG_PREFIX.length) !== "/") {
      return TG_PREFIX + "/" + s.slice(TG_PREFIX.length);
    }
    return s;
  }

  function healAllRefInputs() {
    var bot = (typeof BOT_USERNAME !== "undefined" && BOT_USERNAME)
      ? String(BOT_USERNAME).replace(/^@+/, "")
      : "MishkaRunGame_bot";
    var uid = (typeof myUid === "function") ? String(myUid() || "0") : "0";
    var exact = TG_PREFIX + "/" + bot + "?start=" + uid;
    ["m262-ref-link", "rf-link-in"].forEach(function (id) {
      var el = document.getElementById(id);
      if (!el) return;
      var fixed = normalizeTgUrl(el.value);
      if (fixed !== exact) el.value = exact;
    });
  }

  /* Плавная стрелка Апгрейда через CSS transition на #m309-rotor (работает на 60–120 Гц в iOS WebView) */
  var curDeg = 0;
  var busyUpg = false;

  function ensureRotor327() {
    var rw = document.getElementById("u2-ringwrap");
    if (!rw) return null;
    var r = document.getElementById("m309-rotor");
    if (!r) {
      r = document.createElement("div");
      r.id = "m309-rotor";
      rw.appendChild(r);
    }
    return r;
  }

  window.addEventListener("click", function (e) {
    if (!e.target || !e.target.closest) return;
    var goBtn = e.target.closest("#u2-go");
    if (!goBtn) return;

    e.stopImmediatePropagation();
    e.preventDefault();
    if (busyUpg) return;

    var sel = document.querySelector("#u2-gifts .u2-g.sel") || document.querySelector("#u2-gifts .u2-g");
    var gid = sel ? (sel.getAttribute("data-gid") || "5170233102089322756") : "5170233102089322756";
    var betEl = document.getElementById("u2-bet");
    var stake = Math.max(1, Math.min(100, parseInt((betEl && betEl.value) || "10", 10) || 10));
    if (betEl) betEl.value = String(stake);

    var bal = Math.floor((typeof state !== "undefined" && state && Number(state.stars)) || 0);
    if (stake > bal) {
      if (typeof toast === "function") toast("Не хватает звёзд", true);
      return;
    }

    var scr = document.getElementById("upg2-screen");
    var rotor = ensureRotor327();
    busyUpg = true;
    goBtn.disabled = true;
    goBtn.textContent = "Крутим…";
    if (scr) scr.classList.add("rolling");

    apiPost("/api/upgrade/roll", {
      initData: (typeof tg !== "undefined" && tg.initData) ? tg.initData : "",
      stake: stake,
      gift_id: gid
    }).then(function (r) {
      if (!r || !r.ok) {
        busyUpg = false;
        goBtn.disabled = false;
        goBtn.textContent = "⬆️ Апгрейд за " + stake + " ⭐";
        if (scr) scr.classList.remove("rolling");
        var msg = (r && r.error === "maintenance") ? "Бот обновляется — попробуй позже"
          : (r && r.error === "stars") ? "Не хватает звёзд"
          : (r && r.error === "range") ? "Ставка от 1 до 100 ⭐"
          : "Сервер не ответил";
        if (typeof toast === "function") toast(msg, true);
        return;
      }

      var fast = document.body.classList.contains("m289-fast-ui");
      var durMs = fast ? 420 : 2400;
      var ch = Math.min(95, Math.max(1, Number(r.chance) || 10));
      var sweep = ch * 3.6;
      var pad = Math.min(3.2, sweep * 0.16);
      var stopMod = r.win
        ? (-sweep / 2 + pad + Math.random() * Math.max(0.5, sweep - pad * 2))
        : (sweep / 2 + 3.5 + Math.random() * Math.max(1, 360 - sweep - 7));
      var curMod = ((curDeg % 360) + 360) % 360;
      var delta = ((stopMod - curMod) % 360 + 360) % 360;
      curDeg = curDeg + 360 * (fast ? 1 : 4) + delta;

      if (rotor) {
        rotor.style.setProperty("transition", "transform " + durMs + "ms cubic-bezier(0.14, 0.88, 0.22, 1)", "important");
        void rotor.offsetWidth;
        rotor.style.transform = "rotate(" + curDeg.toFixed(2) + "deg)";
      }

      setTimeout(function () {
        busyUpg = false;
        if (scr) scr.classList.remove("rolling");
        goBtn.disabled = false;
        goBtn.textContent = "⬆️ Апгрейд за " + stake + " ⭐";

        if (typeof state !== "undefined" && state) {
          state.stars = Number(r.stars);
          if (r.win && r.gift && r.gift.id) {
            if (!Array.isArray(state.inv)) state.inv = [];
            state.inv.push(String(r.gift.id));
          }
          if (typeof saveState === "function") saveState();
          if (typeof updateHUD === "function") updateHUD();
        }
        var u2s = document.getElementById("u2-stars");
        if (u2s && r.stars != null) u2s.textContent = String(r.stars);

        if (r.win && r.gift) {
          var wBox = document.getElementById("u2-win");
          var wIc = document.getElementById("u2-wic");
          var wTtl = document.getElementById("u2-wttl");
          if (wIc) wIc.textContent = r.gift.emoji || "🎁";
          if (wTtl) wTtl.textContent = "🎉 Выигран подарок: " + (r.gift.name || "Подарок") + "!";
          if (wBox) wBox.style.display = "flex";
        } else if (typeof toast === "function") {
          toast("Не повезло — ставка сгорела", true);
        }
      }, durMs + 60);
    }).catch(function () {
      busyUpg = false;
      goBtn.disabled = false;
      goBtn.textContent = "⬆️ Апгрейд за " + stake + " ⭐";
      if (scr) scr.classList.remove("rolling");
      if (typeof toast === "function") toast("Ошибка сети", true);
    });
  }, true);

  healAllRefInputs();
  ensureRotor327();
  setInterval(function () {
    if (document.hidden) return;
    healAllRefInputs();
  }, 500);
})();
</script>
<!-- ===== /ПАКЕТ 327 ===== -->
"""

BOT_POST_MAINT_GUARD = """            if _m326_read_state().get("active") and any(
                self.path.startswith(p)
                for p in (
                    "/api/crash/bet",
                    "/api/tower/start",
                    "/api/tower/pick",
                    "/api/arena/bet",
                    "/api/case/open",
                    "/api/upgrade/roll",
                    "/api/dice",
                )
            ):
                _u_m = validate_init_data(data.get("initData", ""))
                if not _u_m or str(_u_m.get("id", "")) != _M326_ADMIN:
                    self._reply(503, b'{"ok": false, "error": "maintenance"}')
                    return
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


def patch_html(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    if "m260-shell" not in text:
        raise RuntimeError("В index.html отсутствует #m260-shell")

    text = re.sub(
        r'"' + re.escape(TG_HOST) + r'"\s*\+\s*botName',
        '"' + TG_HOST + '/" + botName',
        text,
    )
    text = re.sub(
        r"<!-- ===== ПАКЕТ 327[\s\S]*?<!-- ===== /ПАКЕТ 327 ===== -->\s*",
        "",
        text,
    )
    if "</body>" not in text:
        raise RuntimeError("Не найден тег </body>")
    text = text.replace("</body>", FIX_327_HTML + "</body>", 1)
    verify_js(text)
    path.write_text(text, encoding="utf-8")
    print(f"index.html обновлён: Пакет 327 ({len(text)} байт)")


def patch_bot(path: Path) -> None:
    if not path.is_file():
        return
    src = path.read_text(encoding="utf-8")
    src = src.replace('args=("🚀 **Краш**",', 'args=("🚀 <b>Краш</b>",')
    src = src.replace(BOT_POST_MAINT_GUARD, "")
    src = re.sub(
        r'(            try:\s*\n                data = json\.loads\(raw\)\s*\n            except Exception:\s*\n                data = \{\}\s*\n)',
        lambda m: m.group(1) + "\n" + BOT_POST_MAINT_GUARD + "\n",
        src,
        count=1,
    )
    path.write_text(src, encoding="utf-8")
    py_compile.compile(str(path), doraise=True)
    print("bot.py: защита POST на /update и HTML-тег Краша применены")


def main() -> None:
    root = Path(__file__).resolve().parent
    patch_html(root / "index.html")
    patch_bot(root / "bot.py")


if __name__ == "__main__":
    main()
