import py_compile
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

FIX_328_HTML = """<!-- ===== ПАКЕТ 328 · ПЛАВНЫЙ РОТОР АПГРЕЙДА (RAF), ВЕРХНИЙ #toast И ЗАЩИТА ДУБЛЕЙ ===== -->
<style id="m328-fix-style">
#m309-rotor {
  position: absolute !important;
  inset: 0 !important;
  pointer-events: none !important;
  z-index: 6 !important;
  transform-origin: 50% 50% !important;
  transition: none !important;
  animation: none !important;
  will-change: transform !important;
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

#toast {
  position: fixed !important;
  top: calc(14px + env(safe-area-inset-top)) !important;
  bottom: auto !important;
  left: 50% !important;
  transform: translateX(-50%) !important;
  z-index: 220 !important;
  pointer-events: none !important;
}
</style>
<script>
(function () {
  "use strict";
  if (window.__p328MasterFix) return;
  window.__p328MasterFix = 1;

  var raf = window.requestAnimationFrame.bind(window);
  var caf = window.cancelAnimationFrame.bind(window);
  var curDeg = 0;
  var busyUpg = false;
  var upgRaf = 0;

  function ensureRotor328() {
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

  function applyRotorDeg(deg) {
    curDeg = deg;
    var r = ensureRotor328();
    if (r) {
      r.style.transform = "rotate3d(0, 0, 1, " + (deg % 360).toFixed(2) + "deg)";
    }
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
    ensureRotor328();
    busyUpg = true;
    goBtn.disabled = true;
    goBtn.textContent = "Крутим…";
    if (scr) scr.classList.add("rolling");

    var fast = document.body.classList.contains("m289-fast-ui");
    var spinMs = fast ? 140 : 650;
    var brakeMs = fast ? 260 : 1850;
    var speedDeg = 0.68;
    var t0 = Date.now();
    var startAng = curDeg;
    var srv = null;
    var brakeT0 = 0;
    var brakeFrom = 0;
    var brakeSpan = 0;
    var stopped = false;

    function abortUpg(msg) {
      if (stopped) return;
      stopped = true;
      caf(upgRaf);
      busyUpg = false;
      goBtn.disabled = false;
      goBtn.textContent = "⬆️ Апгрейд за " + stake + " ⭐";
      if (scr) scr.classList.remove("rolling");
      if (msg && typeof toast === "function") toast(msg, true);
    }

    apiPost("/api/upgrade/roll", {
      initData: (typeof tg !== "undefined" && tg.initData) ? tg.initData : "",
      stake: stake,
      gift_id: gid
    }).then(function (r) {
      if (stopped) return;
      if (!r || !r.ok) {
        var errMsg = (r && r.error === "maintenance") ? "Бот обновляется — попробуй позже"
          : (r && r.error === "stars") ? "Не хватает звёзд"
          : (r && r.error === "range") ? "Ставка от 1 до 100 ⭐"
          : "Сервер не ответил";
        abortUpg(errMsg);
        return;
      }
      srv = r;
    }).catch(function () {
      abortUpg("Ошибка сети");
    });

    function tickUpg() {
      if (stopped) return;
      var now = Date.now();
      var elapsed = now - t0;

      if (!srv || elapsed < spinMs) {
        if (elapsed > 8000 && !srv) {
          abortUpg("Таймаут сервера");
          return;
        }
        applyRotorDeg(startAng + elapsed * speedDeg);
        upgRaf = raf(tickUpg);
        return;
      }

      if (!brakeT0) {
        brakeT0 = now;
        brakeFrom = curDeg;
        var ch = Math.min(95, Math.max(1, Number(srv.chance) || 10));
        var sweep = ch * 3.6;
        var pad = Math.min(3.2, sweep * 0.16);
        var stopMod = srv.win
          ? (-sweep / 2 + pad + Math.random() * Math.max(0.5, sweep - pad * 2))
          : (sweep / 2 + 3.5 + Math.random() * Math.max(1, 360 - sweep - 7));
        var modNow = ((brakeFrom % 360) + 360) % 360;
        var delta = ((stopMod - modNow) % 360 + 360) % 360;
        brakeSpan = (fast ? 1 : 3) * 360 + delta;
      }

      var p = Math.min(1, (now - brakeT0) / brakeMs);
      var ease = 1 - Math.pow(1 - p, 3.6);
      applyRotorDeg(brakeFrom + brakeSpan * ease);

      if (p < 1) {
        upgRaf = raf(tickUpg);
        return;
      }

      stopped = true;
      busyUpg = false;
      if (scr) scr.classList.remove("rolling");
      goBtn.disabled = false;
      goBtn.textContent = "⬆️ Апгрейд за " + stake + " ⭐";

      if (typeof state !== "undefined" && state) {
        state.stars = Number(srv.stars);
        if (srv.win && srv.gift && srv.gift.id) {
          if (!Array.isArray(state.inv)) state.inv = [];
          state.inv.push(String(srv.gift.id));
        }
        if (typeof saveState === "function") saveState();
        if (typeof updateHUD === "function") updateHUD();
      }
      var u2s = document.getElementById("u2-stars");
      if (u2s && srv.stars != null) u2s.textContent = String(srv.stars);

      if (srv.win && srv.gift) {
        var wBox = document.getElementById("u2-win");
        var wIc = document.getElementById("u2-wic");
        var wTtl = document.getElementById("u2-wttl");
        if (wIc) wIc.textContent = srv.gift.emoji || "🎁";
        if (wTtl) wTtl.textContent = "🎉 Выигран подарок: " + (srv.gift.name || "Подарок") + "!";
        if (wBox) wBox.style.display = "flex";
      } else if (typeof toast === "function") {
        toast("Не повезло — ставка сгорела", true);
      }
    }

    upgRaf = raf(tickUpg);
  }, true);

  ensureRotor328();
})();
</script>
<!-- ===== /ПАКЕТ 328 ===== -->
"""

OLD_MAINT_PATHS = '''                    "/api/upgrade/roll",
                    "/api/dice",
                )'''

NEW_MAINT_PATHS = '''                    "/api/upgrade/roll",
                    "/api/dice",
                    "/api/buygift",
                    "/api/request",
                )'''

OLD_GIFT_DEDUP = '''                    req["id_gift"] = gid'''
NEW_GIFT_DEDUP = '''                    req["id_gift"] = gid
                    _now_ms = int(time.time() * 1000)
                    with LOCK:
                        if any(
                            r.get("uid") == uid
                            and r.get("type") == "gift"
                            and r.get("id_gift") == gid
                            and (_now_ms - int(r.get("time", 0) or 0)) < 4000
                            for r in REQUESTS
                        ):
                            self._reply(200, b'{"ok": true, "dedup": true}')
                            return'''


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
        r"<!-- ===== ПАКЕТ 328[\s\S]*?<!-- ===== /ПАКЕТ 328 ===== -->\s*",
        "",
        text,
    )
    if "</body>" not in text:
        raise RuntimeError("Не найден тег </body>")
    text = text.replace("</body>", FIX_328_HTML + "</body>", 1)
    verify_js(text)
    path.write_text(text, encoding="utf-8")
    print(f"index.html обновлён: Пакет 328 ({len(text)} байт)")


def patch_bot(path: Path) -> None:
    if not path.is_file():
        return
    src = path.read_text(encoding="utf-8")
    if '"/api/buygift"' not in src and OLD_MAINT_PATHS in src:
        src = src.replace(OLD_MAINT_PATHS, NEW_MAINT_PATHS, 1)
    if '"dedup": true' not in src and OLD_GIFT_DEDUP in src:
        src = src.replace(OLD_GIFT_DEDUP, NEW_GIFT_DEDUP, 1)
    path.write_text(src, encoding="utf-8")
    py_compile.compile(str(path), doraise=True)
    print("bot.py: защита /api/buygift + /api/request на /update и дедуп заявок подарков применены")


def main() -> None:
    root = Path(__file__).resolve().parent
    patch_html(root / "index.html")
    patch_bot(root / "bot.py")


if __name__ == "__main__":
    main()
