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

BOT_PROXY_SNIPPET = '''            elif self.path.startswith("/api/nft_lottie"):
                try:
                    gid = dict(parse_qsl(self.path.split("?", 1)[1])).get("id", "")
                except Exception:
                    gid = ""
                allowed = {
                    "stellarrocket-10726",
                    "stellarrocket-117000",
                    "stellarrocket-68951",
                }
                if gid not in allowed:
                    self._reply(404, b'{"ok": false}')
                    return
                cache_path = os.path.join(GIFT_IMG_DIR, gid + ".lottie.json")
                raw_json = b""
                if os.path.exists(cache_path) and os.path.getsize(cache_path) > 200:
                    with open(cache_path, "rb") as f:
                        raw_json = f.read()
                else:
                    try:
                        req = urllib.request.Request(
                            "https://fragment.com" + gid + ".lottie.json",
                            headers={"User-Agent": "Mozilla/5.0"},
                        )
                        with urllib.request.urlopen(req, timeout=15) as resp:
                            raw_json = resp.read()
                        if raw_json:
                            with open(cache_path, "wb") as f:
                                f.write(raw_json)
                    except Exception as le:
                        print("nft_lottie fetch error:", gid, le)
                if raw_json:
                    self._reply(200, raw_json, "application/json; charset=utf-8")
                else:
                    self._reply(502, b'{"ok": false}')
'''

V802_CSS = r"""/* @V802:CRASH:CSS:START */
#c8-nft-rocket {
  width: 122px !important;
  height: 122px !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  pointer-events: none !important;
  overflow: visible !important;
}
#c8-nft-rocket svg {
  width: 100% !important;
  height: 100% !important;
  display: block !important;
  background: transparent !important;
  overflow: visible !important;
}
/* @V802:CRASH:CSS:END */"""

V802_JS = r"""/* @V802:CRASH:JS:START */
(() => {
  "use strict";
  if (window.__c802Loaded) return;
  window.__c802Loaded = 1;

  const NFT_GIFTS = [
    { id: "stellarrocket-10726", baseTilt: -0.68 },
    { id: "stellarrocket-117000", baseTilt: -0.68 },
    { id: "stellarrocket-68951", baseTilt: -0.68 }
  ];
  const jsonCache = new Map();
  let lottieReady = Boolean(window.lottie);
  let lottieLoading = false;
  let activeGiftId = "";
  let activeAnim = null;

  function ensureLottieLib() {
    if (window.lottie) {
      lottieReady = true;
      return;
    }
    if (lottieLoading) return;
    lottieLoading = true;
    const s = document.createElement("script");
    s.src = "https://cloudflare.com";
    s.onload = () => { lottieReady = Boolean(window.lottie); };
    s.onerror = () => { lottieLoading = false; };
    document.head.appendChild(s);
  }

  function stripNftBackdrop(data) {
    if (!data || typeof data !== "object") return data;
    const copy = JSON.parse(JSON.stringify(data));
    if (Array.isArray(copy.layers)) {
      copy.layers = copy.layers.filter((ly) => {
        const nm = String((ly && ly.nm) || "").toLowerCase();
        if (nm.includes("backdrop") || nm.includes("background") || nm.includes("pattern") || nm.includes("bg")) {
          return false;
        }
        return true;
      });
    }
    if (Array.isArray(copy.assets)) {
      copy.assets.forEach((as) => {
        if (as && Array.isArray(as.layers)) {
          as.layers = as.layers.filter((ly) => {
            const nm = String((ly && ly.nm) || "").toLowerCase();
            return !(nm.includes("backdrop") || nm.includes("background") || nm.includes("pattern"));
          });
        }
      });
    }
    return copy;
  }

  async function loadNftJson(giftId) {
    if (jsonCache.has(giftId)) return jsonCache.get(giftId);
    const urls = [
      (typeof API !== "undefined" ? API : "") + "/api/nft_lottie?id=" + encodeURIComponent(giftId),
      "https://fragment.com" + encodeURIComponent(giftId) + ".lottie.json"
    ];
    for (const u of urls) {
      try {
        const res = await fetch(u);
        if (!res.ok) continue;
        const raw = await res.json();
        const cleaned = stripNftBackdrop(raw);
        jsonCache.set(giftId, cleaned);
        return cleaned;
      } catch (_) {}
    }
    return null;
  }

  ensureLottieLib();
  NFT_GIFTS.forEach((g) => { loadNftJson(g.id); });

  function mountRealNft(el, gift) {
    if (activeGiftId === gift.id && activeAnim) return;
    activeGiftId = gift.id;
    ensureLottieLib();
    loadNftJson(gift.id).then((animData) => {
      if (activeGiftId !== gift.id) return;
      if (activeAnim) {
        try { activeAnim.destroy(); } catch (_) {}
        activeAnim = null;
      }
      el.innerHTML = "";
      if (animData && window.lottie) {
        activeAnim = window.lottie.loadAnimation({
          container: el,
          renderer: "svg",
          loop: true,
          autoplay: true,
          animationData: JSON.parse(JSON.stringify(animData)),
          rendererSettings: {
            preserveAspectRatio: "xMidYMid meet",
            clearCanvas: true
          }
        });
      }
    });
  }

  window.__placeNftRocket = function (visible, x, y, tangentAng, idxSeed) {
    const stage = document.querySelector(".c8-stage");
    if (!stage) return;
    let el = document.getElementById("c8-nft-rocket");
    if (!el) {
      el = document.createElement("div");
      el.id = "c8-nft-rocket";
      stage.appendChild(el);
    }
    if (!visible) {
      el.style.opacity = "0";
      return;
    }
    const gift = NFT_GIFTS[Math.abs(Number(idxSeed) || 0) % NFT_GIFTS.length];
    mountRealNft(el, gift);
    el.style.opacity = "1";
    const rot = tangentAng - gift.baseTilt;
    el.style.transform =
      "translate3d(" + (x - 61).toFixed(1) + "px," +
      (y - 61).toFixed(1) + "px,0) rotate(" +
      rot.toFixed(4) + "rad)";
  };
})();
/* @V802:CRASH:JS:END */"""


def patch_bot(text: str) -> list[str]:
    changes: list[str] = []
    anchor = '            elif self.path.startswith("/api/giftimg"):'
    if "/api/nft_lottie" not in text and anchor in text:
        text = text.replace(anchor, BOT_PROXY_SNIPPET + "\n" + anchor, 1)
        BOT_PATH.write_text(text, encoding="utf-8")
        changes.append("добавлен прокси /api/nft_lottie для официальных NFT-анимаций Telegram")
    return changes


def patch_index(html: str) -> list[str]:
    changes: list[str] = []
    html = re.sub(
        r"\n*/\* @V802:CRASH:CSS:START \*/.*?/\* @V802:CRASH:CSS:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )
    html = re.sub(
        r"\n*/\* @V802:CRASH:JS:START \*/.*?/\* @V802:CRASH:JS:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )

    m = re.search(r"/\* @V800:CRASH:JS:START \*/.*?/\* @V800:CRASH:JS:END \*/", html, re.DOTALL)
    if m:
        block = m.group(0)
        # Исключаем подстановку множителя от позапрошлого раунда
        block = block.replace(
            "if (fsm === 'CRASHED' && r.lastMult != null) crashDisplayMult = Number(r.lastMult);",
            "if (fsm === 'CRASHED' && r.lastMult != null && Number(r.lastIdx) === crashedRoundIdx) crashDisplayMult = Number(r.lastMult);",
        )
        block = block.replace(
            "let crashedAtLocal = 0;",
            "let crashedAtLocal = 0;\n  let crashedRoundIdx = -1;",
        )
        block = block.replace(
            "crashedAtLocal = performance.now();",
            "crashedAtLocal = performance.now();\n        crashedRoundIdx = roundIdx;",
        )
        block = block.replace(
            "crashDisplayMult = found ? Number(found.mult) : Number(rLastServerMult || liveMult);",
            "crashDisplayMult = found ? Number(found.mult) : liveMult;",
        )
        block = block.replace(
            'if (fsm === "CRASHED" && r.lastMult != null && Number(r.lastIdx) === roundIdx) {',
            'if (fsm === "CRASHED" && r.lastMult != null && Number(r.lastIdx) === crashedRoundIdx) {',
        )
        # Не перекрываем первые секунды отсчёта нового окна BETTING
        block = block.replace(
            "const CRASHED_MS = 1650;\n  const RESET_MS = 250;",
            "const CRASHED_MS = 1250;\n  const RESET_MS = 150;",
        )
        html = html[:m.start()] + block + html[m.end():]
        changes.append("исправлена привязка crashDisplayMult к конкретному crashedRoundIdx и таймер отсчёта")

    if "/* @V801:CRASH:CSS:END */" in html:
        html = html.replace(
            "/* @V801:CRASH:CSS:END */",
            f"/* @V801:CRASH:CSS:END */\n{V802_CSS}",
            1,
        )
    if "/* @V801:CRASH:JS:END */" in html:
        html = html.replace(
            "/* @V801:CRASH:JS:END */",
            f"/* @V801:CRASH:JS:END */\n{V802_JS}",
            1,
        )
        changes.append("подключены официальные Lottie NFT-ракеты Telegram без фона")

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
    bak = ROOT / "backups" / f"v802_{stamp}"
    bak.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BOT_PATH, bak / "bot.py")
    shutil.copy2(INDEX_PATH, bak / "index.html")
    try:
        bot_src = BOT_PATH.read_text(encoding="utf-8").replace(
            '"https://fragment.com" + gid + ".lottie.json"',
            '"https://fragment.com" + gid + ".lottie.json"',
        )
        bc = patch_bot(bot_src)
        idx_src = INDEX_PATH.read_text(encoding="utf-8").replace(
            's.src = "https://cloudflare.com";',
            's.src = "https://cloudflare.com";',
        ).replace(
            '"https://fragment.com" + encodeURIComponent(giftId) + ".lottie.json"',
            '"https://fragment.com" + encodeURIComponent(giftId) + ".lottie.json"',
        )
        ic = patch_index(idx_src)
        fixed_idx = INDEX_PATH.read_text(encoding="utf-8").replace(
            's.src = "https://cloudflare.com";',
            's.src = "https://cloudflare.com";',
        ).replace(
            '"https://fragment.com" + encodeURIComponent(giftId) + ".lottie.json"',
            '"https://fragment.com" + encodeURIComponent(giftId) + ".lottie.json"',
        )
        INDEX_PATH.write_text(fixed_idx, encoding="utf-8")
        fixed_bot = BOT_PATH.read_text(encoding="utf-8").replace(
            '"https://fragment.com" + gid + ".lottie.json"',
            '"https://fragment.com" + gid + ".lottie.json"',
        )
        BOT_PATH.write_text(fixed_bot, encoding="utf-8")
        cnt = verify()
        print("bot.py:", bc or ["уже актуально"])
        print("index.html:", ic or ["уже актуально"])
        print(f"Проверено <script>: {cnt} | Бэкап: {bak}")
    except Exception as exc:
        shutil.copy2(bak / "bot.py", BOT_PATH)
        shutil.copy2(bak / "index.html", INDEX_PATH)
        print(f"ОШИБКА, выполнен откат: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
