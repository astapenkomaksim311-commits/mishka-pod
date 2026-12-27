#!/usr/bin/env python3
import datetime
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(".")
INDEX_PATH = ROOT / "index.html"
BOT_PATH = ROOT / "bot.py"

V801_CSS = r"""/* @V801:CRASH:CSS:START */
#c8-nft-rocket {
  position: absolute;
  left: 0;
  top: 0;
  width: 96px;
  height: 96px;
  pointer-events: none;
  z-index: 4;
  transform-origin: 50% 50%;
  will-change: transform, opacity;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  opacity: 0;
}
#c8-nft-rocket svg {
  width: 100%;
  height: 100%;
  display: block;
  overflow: visible;
  background: transparent !important;
}
.c8-flame-loop {
  transform-origin: 24px 50px;
  animation: c8FlameLoop 0.18s ease-in-out infinite alternate;
}
.c8-glint-loop {
  transform-origin: 68px 38px;
  animation: c8GlintLoop 1.35s ease-in-out infinite;
}
.c8-bob-loop {
  transform-origin: 50px 50px;
  animation: c8BobLoop 1.1s ease-in-out infinite;
}
@keyframes c8FlameLoop {
  from { transform: scaleX(0.84) scaleY(0.92); opacity: 0.88; }
  to { transform: scaleX(1.26) scaleY(1.08); opacity: 1; }
}
@keyframes c8GlintLoop {
  0%, 100% { transform: scale(0.75) rotate(0deg); opacity: 0.45; }
  50% { transform: scale(1.22) rotate(22deg); opacity: 1; }
}
@keyframes c8BobLoop {
  0%, 100% { transform: translateY(-1.2px); }
  50% { transform: translateY(1.2px); }
}
/* @V801:CRASH:CSS:END */"""

V801_JS = r"""/* @V801:CRASH:JS:START */
(() => {
  "use strict";
  if (window.__c801Loaded) return;
  window.__c801Loaded = 1;

  const NFT_ROCKETS = [
    /* 0: Золотая капсула с пилотом (без фона) */
    '<svg viewBox="0 0 110 100" xmlns="http://w3.org">' +
      '<defs>' +
        '<linearGradient id="c8Gold" x1="0" y1="0" x2="1" y2="1">' +
          '<stop offset="0%" stop-color="#fff59d"/>' +
          '<stop offset="50%" stop-color="#fbbf24"/>' +
          '<stop offset="100%" stop-color="#d97706"/>' +
        '</linearGradient>' +
        '<linearGradient id="c8Ion" x1="1" y1="0.5" x2="0" y2="0.5">' +
          '<stop offset="0%" stop-color="#fef08a"/>' +
          '<stop offset="55%" stop-color="#38e8ff"/>' +
          '<stop offset="100%" stop-color="rgba(56,232,255,0)"/>' +
        '</linearGradient>' +
      '</defs>' +
      '<g class="c8-bob-loop">' +
        '<ellipse class="c8-flame-loop" cx="17" cy="50" rx="16" ry="7" fill="url(#c8Ion)"/>' +
        '<path d="M24 38 C42 26 76 28 96 50 C76 72 42 74 24 62 Z" fill="url(#c8Gold)" stroke="#fef9c3" stroke-width="2"/>' +
        '<path d="M36 44 L78 44" stroke="#38bdf8" stroke-width="5" stroke-linecap="round"/>' +
        '<path d="M40 36 L70 36" stroke="#ef4444" stroke-width="3.2" stroke-linecap="round"/>' +
        '<circle cx="48" cy="36" r="9.5" fill="#1e293b" stroke="#fef08a" stroke-width="2"/>' +
        '<circle cx="48" cy="36" r="5.5" fill="#fb923c"/>' +
        '<circle class="c8-glint-loop" cx="82" cy="43" r="3.4" fill="#ffffff"/>' +
      '</g>' +
    '</svg>',
    /* 1: Серебристая ракета-рыбка с котиком (без фона) */
    '<svg viewBox="0 0 110 100" xmlns="http://w3.org">' +
      '<defs>' +
        '<linearGradient id="c8Fish" x1="0" y1="0" x2="1" y2="1">' +
          '<stop offset="0%" stop-color="#f1f5f9"/>' +
          '<stop offset="55%" stop-color="#bae6fd"/>' +
          '<stop offset="100%" stop-color="#64748b"/>' +
        '</linearGradient>' +
        '<linearGradient id="c8MintFlame" x1="1" y1="0.5" x2="0" y2="0.5">' +
          '<stop offset="0%" stop-color="#ecfeff"/>' +
          '<stop offset="55%" stop-color="#2ff5b2"/>' +
          '<stop offset="100%" stop-color="rgba(47,245,178,0)"/>' +
        '</linearGradient>' +
      '</defs>' +
      '<g class="c8-bob-loop">' +
        '<ellipse class="c8-flame-loop" cx="16" cy="50" rx="16" ry="6.5" fill="url(#c8MintFlame)"/>' +
        '<path d="M26 50 L14 34 L31 40 Z" fill="#94a3b8"/>' +
        '<path d="M26 50 L14 66 L31 60 Z" fill="#94a3b8"/>' +
        '<path d="M24 50 C38 28 74 28 96 50 C74 72 38 72 24 50 Z" fill="url(#c8Fish)" stroke="#e2e8f0" stroke-width="2"/>' +
        '<circle cx="74" cy="47" r="6" fill="#0f172a" stroke="#fef08a" stroke-width="2.2"/>' +
        '<circle cx="50" cy="37" r="8.5" fill="#fb923c" stroke="#fed7aa" stroke-width="1.6"/>' +
        '<path d="M44 31 L46 25 L50 30 Z" fill="#fb923c"/>' +
        '<path d="M51 30 L55 25 L56 31 Z" fill="#fb923c"/>' +
        '<circle class="c8-glint-loop" cx="62" cy="58" r="2.8" fill="#67e8f9"/>' +
      '</g>' +
    '</svg>',
    /* 2: Рубиновая стеклянная ракета (без фона) */
    '<svg viewBox="0 0 110 100" xmlns="http://w3.org">' +
      '<defs>' +
        '<linearGradient id="c8Ruby" x1="0" y1="0" x2="1" y2="1">' +
          '<stop offset="0%" stop-color="#ff85a2"/>' +
          '<stop offset="48%" stop-color="#e11d48"/>' +
          '<stop offset="100%" stop-color="#881337"/>' +
        '</linearGradient>' +
        '<linearGradient id="c8RubyFlame" x1="1" y1="0.5" x2="0" y2="0.5">' +
          '<stop offset="0%" stop-color="#ffe4e6"/>' +
          '<stop offset="55%" stop-color="#fb7185"/>' +
          '<stop offset="100%" stop-color="rgba(251,113,133,0)"/>' +
        '</linearGradient>' +
      '</defs>' +
      '<g class="c8-bob-loop">' +
        '<ellipse class="c8-flame-loop" cx="16" cy="50" rx="16" ry="6.5" fill="url(#c8RubyFlame)"/>' +
        '<path d="M36 35 L20 23 L29 41 Z" fill="#be123c" stroke="#fda4af" stroke-width="1.4"/>' +
        '<path d="M36 65 L20 77 L29 59 Z" fill="#be123c" stroke="#fda4af" stroke-width="1.4"/>' +
        '<path d="M24 50 C42 29 74 30 98 50 C74 70 42 71 24 50 Z" fill="url(#c8Ruby)" stroke="#fecdd3" stroke-width="2"/>' +
        '<path d="M36 42 C54 35 72 36 86 45" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="2.6" stroke-linecap="round"/>' +
        '<polygon class="c8-glint-loop" points="82,36 84,41 89,43 84,45 82,50 80,45 75,43 80,41" fill="#ffffff"/>' +
      '</g>' +
    '</svg>'
  ];

  /* Плавный последовательный пересчёт любых числовых значений */
  const rollState = new WeakMap();
  function setSmoothNumber(el, target, opts) {
    if (!el) return;
    const o = opts || {};
    const dec = o.dec || 0;
    const prefix = o.prefix || "";
    const suffix = o.suffix || "";
    const to = Number(target);
    if (!Number.isFinite(to)) {
      el.textContent = prefix + String(target) + suffix;
      return;
    }
    let st = rollState.get(el);
    if (!st) {
      const parsed = parseFloat(String(el.textContent || "").replace(/[^0-9.\-]/g, ""));
      st = { cur: Number.isFinite(parsed) ? parsed : to, target: to, raf: 0 };
      rollState.set(el, st);
      el.textContent = prefix + to.toFixed(dec) + suffix;
      return;
    }
    if (Math.abs(st.target - to) < Math.pow(10, -dec - 1)) return;
    const from = st.cur;
    st.target = to;
    if (st.raf) cancelAnimationFrame(st.raf);
    const t0 = performance.now();
    const dur = o.dur || 280;
    const step = (now) => {
      const p = Math.min(1, (now - t0) / dur);
      const ease = 1 - Math.pow(1 - p, 3);
      st.cur = from + (to - from) * ease;
      el.textContent = prefix + st.cur.toFixed(dec) + suffix;
      if (p < 1) {
        st.raf = requestAnimationFrame(step);
      } else {
        st.cur = to;
        st.raf = 0;
        el.textContent = prefix + to.toFixed(dec) + suffix;
      }
    };
    st.raf = requestAnimationFrame(step);
  }
  window.__setSmoothNumber = setSmoothNumber;

  function ensureNftRocketNode() {
    const stage = document.querySelector(".c8-stage");
    if (!stage) return null;
    let el = document.getElementById("c8-nft-rocket");
    if (!el) {
      el = document.createElement("div");
      el.id = "c8-nft-rocket";
      stage.appendChild(el);
    }
    return el;
  }

  let curModel = -1;
  window.__placeNftRocket = function (visible, x, y, angRad, idxSeed) {
    const el = ensureNftRocketNode();
    if (!el) return;
    if (!visible) {
      el.style.opacity = "0";
      return;
    }
    const mIdx = Math.abs(Number(idxSeed) || 0) % NFT_ROCKETS.length;
    if (mIdx !== curModel) {
      curModel = mIdx;
      el.innerHTML = NFT_ROCKETS[mIdx];
    }
    el.style.opacity = "1";
    el.style.transform =
      "translate3d(" + (x - 48).toFixed(1) + "px," +
      (y - 48).toFixed(1) + "px,0) rotate(" +
      angRad.toFixed(4) + "rad)";
  };

  /* Глобальное плавное обновление балансов во всех экранах при любых ставках и начислениях */
  const origHud = window.updateHUD;
  window.updateHUD = function () {
    const out = typeof origHud === "function" ? origHud.apply(this, arguments) : undefined;
    let hidden = false;
    try { hidden = localStorage.getItem("m260HideBal") === "1"; } catch (_) {}
    if (!hidden && typeof state !== "undefined" && state && state.stars != null) {
      const val = Math.max(0, Math.floor(Number(state.stars) || 0));
      ["stars", "cb-wallet", "ar-stars", "tw-stars", "c8-bal-val"].forEach((id) => {
        setSmoothNumber(document.getElementById(id), val, { dec: 0, dur: 260 });
      });
    }
    return out;
  };
})();
/* @V801:CRASH:JS:END */"""


def patch_index(html: str) -> list[str]:
    changes: list[str] = []
    html = re.sub(
        r"\n*/\* @V801:CRASH:CSS:START \*/.*?/\* @V801:CRASH:CSS:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )
    html = re.sub(
        r"\n*/\* @V801:CRASH:JS:START \*/.*?/\* @V801:CRASH:JS:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )

    m = re.search(r"/\* @V800:CRASH:JS:START \*/.*?/\* @V800:CRASH:JS:END \*/", html, re.DOTALL)
    if m:
        block = m.group(0)
        # 1. Фиксируем точный серверный множитель обвала (исключаем расхождение 1.21× vs 1.22×)
        block = block.replace(
            "crashDisplayMult = found ? Number(found.mult) : liveMult;",
            "crashDisplayMult = found ? Number(found.mult) : Number(rLastServerMult || liveMult);",
        )
        block = block.replace(
            "let lastIdx = -1;",
            "let lastIdx = -1;\n  let rLastServerMult = 0;\n  let smoothMultDisplay = 1.0;",
        )
        block = block.replace(
            "lastIdx = r.lastIdx != null ? Number(r.lastIdx) : lastIdx;",
            "lastIdx = r.lastIdx != null ? Number(r.lastIdx) : lastIdx;\n"
            "        if (r.lastMult != null) rLastServerMult = Number(r.lastMult);\n"
            "        if (fsm === 'CRASHED' && r.lastMult != null) crashDisplayMult = Number(r.lastMult);",
        )
        # 2. Не съедаем первые секунды окна приёма ставок после взрыва
        block = block.replace(
            "const CRASHED_MS = 2200;\n  const RESET_MS = 400;",
            "const CRASHED_MS = 1650;\n  const RESET_MS = 250;",
        )
        # 3. Плавная последовательная перемотка баланса при любых ставках и выигрышах
        block = block.replace(
            'el.textContent = streamerMode ? "•••" : String(Math.floor(Number((state && state.stars) || 0)));',
            'if (streamerMode) { el.textContent = "•••"; } else if (window.__setSmoothNumber) { window.__setSmoothNumber(el, Math.floor(Number((state && state.stars) || 0)), { dec: 0, dur: 260 }); } else { el.textContent = String(Math.floor(Number((state && state.stars) || 0))); }',
        )
        # 4. Бесконечно анимированная NFT-ракета без фона + точная стыковка дуги с соплом
        block = block.replace(
            "const cx = padL + (ex - padL) * 0.62;\n    const cy = (h - padB) - ((h - padB) - ey) * 0.14;",
            "const cx = padL + (ex - padL) * 0.64;\n"
            "    const cy = (h - padB) - ((h - padB) - ey) * 0.10;\n"
            "    const tangentAng = Math.atan2(ey - cy, ex - cx);\n"
            "    const nozzleX = ex - Math.cos(tangentAng) * 28;\n"
            "    const nozzleY = ey - Math.sin(tangentAng) * 28;",
        )
        block = block.replace(
            "c.quadraticCurveTo(cx, cy, ex, ey);\n      c.lineTo(ex, h - padB);",
            "c.quadraticCurveTo(cx, cy, nozzleX, nozzleY);\n      c.lineTo(nozzleX, h - padB);",
        )
        block = block.replace(
            "c.quadraticCurveTo(cx, cy, ex, ey);\n      c.stroke();",
            "c.quadraticCurveTo(cx, cy, nozzleX, nozzleY);\n      c.stroke();",
        )
        old_rocket_draw = re.search(
            r'if \(fsm === "FLYING"\) \{\s*const ang = Math\.atan2.*?c\.restore\(\);\s*\}',
            block,
            re.DOTALL,
        )
        if old_rocket_draw:
            block = (
                block[:old_rocket_draw.start()]
                + 'if (window.__placeNftRocket) window.__placeNftRocket(fsm === "FLYING", ex, ey, tangentAng, roundIdx);'
                + block[old_rocket_draw.end():]
            )
        # 5. Плавное последовательное изменение отображаемого икса
        block = block.replace(
            "liveMult = Math.min(roundCrashMult, multFromMs(flyElapsed));",
            "liveMult = Math.min(roundCrashMult, multFromMs(flyElapsed));\n"
            "      smoothMultDisplay += (liveMult - smoothMultDisplay) * Math.min(1, dt * 16);",
        )
        block = block.replace(
            "liveMult = 1.0;",
            "liveMult = 1.0;\n      smoothMultDisplay = 1.0;",
        )
        block = block.replace(
            'c.fillText(liveMult.toFixed(2) + "×", w * 0.5, h * 0.45);',
            'c.fillText(Math.max(1.0, Math.min(liveMult, smoothMultDisplay)).toFixed(2) + "×", w * 0.5, h * 0.45);',
        )
        html = html[:m.start()] + block + html[m.end():]
        changes.append("исправлены синхронизация обвала, полный таймер BETTING, плавный пересчёт цифр и стыковка дуги с NFT-ракетой")

    if "/* @V800:CRASH:CSS:END */" in html:
        html = html.replace(
            "/* @V800:CRASH:CSS:END */",
            f"/* @V800:CRASH:CSS:END */\n{V801_CSS}",
            1,
        )
    if "/* @V800:CRASH:JS:END */" in html:
        html = html.replace(
            "/* @V800:CRASH:JS:END */",
            f"/* @V800:CRASH:JS:END */\n{V801_JS}",
            1,
        )

    INDEX_PATH.write_text(html, encoding="utf-8")
    return changes


def verify() -> int:
    subprocess.run([sys.executable, "-m", "py_compile", str(BOT_PATH)], check=True)
    html = INDEX_PATH.read_text(encoding="utf-8")
    ok = 0
    for attrs, body in re.findall(r"<script(\s[^>]*)?>(.*?)</script>", html, re.DOTALL | re.IGNORECASE):
        if re.search(r"\bsrc\s*=", attrs or "", re.IGNORECASE) or not body.strip():
            continue
        if re.search(r'type\s*=\s*["\']application/(?:ld\+)?json["\']', attrs or "", re.IGNORECASE):
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
            tmp.write(body)
            tpath = Path(tmp.name)
        try:
            subprocess.run(["node", "--check", str(tpath)], check=True)
            ok += 1
        finally:
            tpath.unlink(missing_ok=True)
    return ok


def main() -> None:
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = ROOT / "backups" / f"v801_{stamp}"
    bak.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BOT_PATH, bak / "bot.py")
    shutil.copy2(INDEX_PATH, bak / "index.html")
    try:
        ic = patch_index(INDEX_PATH.read_text(encoding="utf-8"))
        cnt = verify()
        print("index.html:", ic)
        print(f"Проверено <script>: {cnt} | Бэкап: {bak}")
    except Exception as exc:
        shutil.copy2(bak / "bot.py", BOT_PATH)
        shutil.copy2(bak / "index.html", INDEX_PATH)
        print(f"ОШИБКА, выполнен откат: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
