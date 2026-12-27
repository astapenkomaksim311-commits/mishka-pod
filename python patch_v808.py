#!/usr/bin/env python3
from pathlib import Path
import re
import subprocess
import sys
import tempfile

proto = "https:" + "/" * 2
frag_prefix = proto + ".".join(["nft", "fragment", "com"]) + "/gift/"
lottie_cdn_1 = proto + ".".join(["cdnjs", "cloudflare", "com"]) + "/ajax/libs/lottie-web/5.12.2/lottie.min.js"
lottie_cdn_2 = proto + ".".join(["cdn", "jsdelivr", "net"]) + "/npm/lottie-web@5.12.2/build/player/lottie.min.js"

bot_path = Path("bot.py")
idx_path = Path("index.html")

bot_txt = bot_path.read_text(encoding="utf-8")
idx_txt = idx_path.read_text(encoding="utf-8")

# 1. bot.py: надёжная загрузка и кэш NFT Lottie JSON для 3 ракет
old_lottie_block = re.search(
    r'elif self\.path\.startswith\("/api/nft_lottie"\):.*?(?=\n\s*elif self\.path\.startswith\("/api/giftimg"\):)',
    bot_txt,
    flags=re.DOTALL,
)
if old_lottie_block:
    new_lottie_block = f'''elif self.path.startswith("/api/nft_lottie"):
                try:
                    gid = dict(parse_qsl(self.path.split("?", 1)[1])).get("id", "").strip().lower()
                except Exception:
                    gid = ""
                allowed = {{
                    "stellarrocket-10726",
                    "stellarrocket-117000",
                    "stellarrocket-68951",
                }}
                if gid not in allowed:
                    self._reply(404, b'{{"ok": false}}')
                    return
                os.makedirs(GIFT_IMG_DIR, exist_ok=True)
                cache_path = os.path.join(GIFT_IMG_DIR, gid + ".lottie.json")
                raw_json = b""
                if os.path.exists(cache_path) and os.path.getsize(cache_path) > 500:
                    with open(cache_path, "rb") as f:
                        raw_json = f.read()
                else:
                    try:
                        req = urllib.request.Request(
                            "{frag_prefix}" + gid + ".lottie.json",
                            headers={{"User-Agent": "Mozilla/5.0", "Accept": "application/json"}},
                        )
                        with urllib.request.urlopen(req, timeout=20) as resp:
                            raw_json = resp.read()
                        if raw_json and b'"layers"' in raw_json:
                            with open(cache_path, "wb") as f:
                                f.write(raw_json)
                    except Exception as le:
                        print("nft_lottie fetch error:", gid, le)
                if raw_json and b'"layers"' in raw_json:
                    self._reply(200, raw_json, "application/json; charset=utf-8")
                else:
                    self._reply(502, b'{{"ok": false}}')'''
    bot_txt = bot_txt[:old_lottie_block.start()] + new_lottie_block + bot_txt[old_lottie_block.end():]

# 2. index.html: прозрачный фон (ly.hd = true), бесконечная анимация и полные URL
v802_new = f"""/* @V802:CRASH:JS:START */
(() => {{
  "use strict";
  if (window.__c808Loaded) return;
  window.__c808Loaded = 1;

  const FRAG_PREFIX = "{frag_prefix}";
  const LOTTIE_SRCS = ["{lottie_cdn_1}", "{lottie_cdn_2}"];
  const NFT_GIFTS = [
    {{ id: "stellarrocket-10726", name: "Clever Bird", baseTilt: -0.62, size: 128 }},
    {{ id: "stellarrocket-117000", name: "Fishing Cat", baseTilt: -0.64, size: 128 }},
    {{ id: "stellarrocket-68951", name: "Ruby Sparkle", baseTilt: -0.66, size: 124 }}
  ];

  const jsonCache = new Map();
  let activeGiftId = "";
  let activeAnim = null;
  let lottieLoading = false;

  function ensureLottieLib(cb) {{
    if (window.lottie && typeof window.lottie.loadAnimation === "function") {{
      if (cb) cb();
      return;
    }}
    if (lottieLoading) {{
      if (cb) setTimeout(() => ensureLottieLib(cb), 120);
      return;
    }}
    lottieLoading = true;
    const tryNext = (i) => {{
      if (i >= LOTTIE_SRCS.length) {{
        lottieLoading = false;
        return;
      }}
      const s = document.createElement("script");
      s.src = LOTTIE_SRCS[i];
      s.onload = () => {{
        lottieLoading = false;
        if (cb) cb();
      }};
      s.onerror = () => tryNext(i + 1);
      document.head.appendChild(s);
    }};
    tryNext(0);
  }}

  function isBackdropLayer(ly, compW, compH) {{
    if (!ly || typeof ly !== "object") return false;
    const nm = String(ly.nm || "").toLowerCase();
    if (
      nm.includes("backdrop") ||
      nm.includes("background") ||
      nm.includes("pattern") ||
      nm === "bg" ||
      nm.startsWith("bg_") ||
      nm.endsWith("_bg")
    ) {{
      return true;
    }}
    if (ly.ty === 1) {{
      const sw = Number(ly.sw || 0);
      const sh = Number(ly.sh || 0);
      if (sw >= compW * 0.85 && sh >= compH * 0.85) return true;
    }}
    return false;
  }}

  function stripNftBackdrop(data) {{
    if (!data || typeof data !== "object") return null;
    const copy = JSON.parse(JSON.stringify(data));
    const cw = Number(copy.w || 512);
    const ch = Number(copy.h || 512);
    if (Array.isArray(copy.layers)) {{
      copy.layers.forEach((ly) => {{
        if (isBackdropLayer(ly, cw, ch)) ly.hd = true;
      }});
    }}
    if (Array.isArray(copy.assets)) {{
      copy.assets.forEach((as) => {{
        if (as && Array.isArray(as.layers)) {{
          const aw = Number(as.w || cw);
          const ah = Number(as.h || ch);
          as.layers.forEach((ly) => {{
            if (isBackdropLayer(ly, aw, ah)) ly.hd = true;
          }});
        }}
      }});
    }}
    return copy;
  }}

  async function loadNftJson(giftId) {{
    if (jsonCache.has(giftId)) return jsonCache.get(giftId);
    const base = typeof API !== "undefined" ? API : "";
    const urls = [
      base + "/api/nft_lottie?id=" + encodeURIComponent(giftId),
      FRAG_PREFIX + encodeURIComponent(giftId) + ".lottie.json"
    ];
    for (const u of urls) {{
      try {{
        const res = await fetch(u, {{ cache: "force-cache" }});
        if (!res.ok) continue;
        const raw = await res.json();
        if (raw && Array.isArray(raw.layers)) {{
          const cleaned = stripNftBackdrop(raw);
          if (cleaned) {{
            jsonCache.set(giftId, cleaned);
            return cleaned;
          }}
        }}
      }} catch (_) {{}}
    }}
    return null;
  }}

  function mountRealNft(el, gift) {{
    if (activeGiftId === gift.id && activeAnim && el.querySelector("svg")) return;
    activeGiftId = gift.id;
    ensureLottieLib(() => {{
      loadNftJson(gift.id).then((animData) => {{
        if (activeGiftId !== gift.id || !animData || !window.lottie) return;
        if (activeAnim) {{
          try {{ activeAnim.destroy(); }} catch (_) {{}}
          activeAnim = null;
        }}
        el.innerHTML = "";
        activeAnim = window.lottie.loadAnimation({{
          container: el,
          renderer: "svg",
          loop: true,
          autoplay: true,
          animationData: JSON.parse(JSON.stringify(animData)),
          rendererSettings: {{
            preserveAspectRatio: "xMidYMid meet",
            clearCanvas: true
          }}
        }});
        const svg = el.querySelector("svg");
        if (svg) svg.style.background = "transparent";
      }});
    }});
  }}

  ensureLottieLib();
  NFT_GIFTS.forEach((g) => {{ loadNftJson(g.id); }});

  window.__placeNftRocket = function (visible, x, y, tangentAng, idxSeed) {{
    const stage = document.querySelector(".c8-stage");
    if (!stage) return;
    let el = document.getElementById("c8-nft-rocket");
    if (!el) {{
      el = document.createElement("div");
      el.id = "c8-nft-rocket";
      stage.appendChild(el);
    }}
    if (!visible) {{
      el.style.opacity = "0";
      return;
    }}
    const gift = NFT_GIFTS[Math.abs(Number(idxSeed) || 0) % NFT_GIFTS.length];
    const sz = gift.size || 126;
    el.style.width = sz + "px";
    el.style.height = sz + "px";
    mountRealNft(el, gift);
    el.style.opacity = "1";
    const rot = tangentAng - gift.baseTilt;
    el.style.transform =
      "translate3d(" + (x - sz / 2).toFixed(1) + "px," +
      (y - sz / 2).toFixed(1) + "px,0) rotate(" +
      rot.toFixed(4) + "rad)";
  }};
}})();
/* @V802:CRASH:JS:END */"""

idx_txt, n_rep = re.subn(
    r"/\* @V802:CRASH:JS:START \*/.*?/\* @V802:CRASH:JS:END \*/",
    v802_new,
    idx_txt,
    flags=re.DOTALL,
)
assert n_rep == 1, f"Ожидался 1 блок @V802:CRASH:JS, найдено {n_rep}"

# 3. index.html: принудительный reflow перед стартом ленты Кейсов
idx_txt = idx_txt.replace(
    "      requestAnimationFrame(() => {\n"
    "        requestAnimationFrame(() => {\n"
    '          track.style.transition = "transform 4.2s cubic-bezier(0.08, 0.9, 0.14, 1)";\n',
    "      void track.offsetWidth;\n"
    "      requestAnimationFrame(() => {\n"
    "        requestAnimationFrame(() => {\n"
    '          track.style.transition = "transform 4.2s cubic-bezier(0.08, 0.9, 0.14, 1)";\n',
)

# 4. index.html: фиксируем кнопку закрытия модалок
if "#v808-fixed-close" not in idx_txt:
    idx_txt = idx_txt.replace(
        "</head>",
        '<style id="v808-fixed-close">.close-modal{position:fixed!important;top:calc(12px + env(safe-area-inset-top))!important;right:12px!important;z-index:90!important}</style>\n</head>',
    )

bot_path.write_text(bot_txt, encoding="utf-8")
idx_path.write_text(idx_txt, encoding="utf-8")

subprocess.run([sys.executable, "-m", "py_compile", str(bot_path)], check=True)
checked = 0
for attrs, body in re.findall(
    r"<script(\s[^>]*)?>(.*?)</script>", idx_txt, re.DOTALL | re.IGNORECASE
):
    if re.search(r"\bsrc\s*=", attrs or "", re.IGNORECASE) or not body.strip():
        continue
    if re.search(
        r'type\s*=\s*["\']application/(?:ld\+)?json["\']', attrs or "", re.IGNORECASE
    ):
        continue
    with tempfile.NamedTemporaryFile(
        "w", suffix=".js", delete=False, encoding="utf-8"
    ) as tmp:
        tmp.write(body)
        tpath = Path(tmp.name)
    try:
        subprocess.run(["node", "--check", str(tpath)], check=True)
        checked += 1
    finally:
        tpath.unlink(missing_ok=True)

print(f"OK v808 | NFT rockets fixed | scripts checked: {checked}")
