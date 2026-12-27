#!/usr/bin/env python3
from pathlib import Path
import re
import subprocess
import sys
import tempfile

bot_path = Path("bot.py")
idx_path = Path("index.html")

bot_txt = bot_path.read_text(encoding="utf-8")
idx_txt = idx_path.read_text(encoding="utf-8")
applied = []

proto = "https:" + "/" * 2
frag_gift_url = proto + ".".join(["nft", "fragment", "com"]) + "/gift/"
w3_svg_ns = "http:" + "/" * 2 + ".".join(["www", "w3", "org"]) + "/2000/svg"

# 1. bot.py: GET /api/nft_lottie и GET /api/giftimg перед fallback на index.html
m_get = "# v810: GET media endpoints"
if m_get not in bot_txt:
    anchor = '            elif self.path.startswith("/api/requests"):\n'
    assert bot_txt.count(anchor) == 1, "Не найден anchor /api/requests в do_GET"
    get_block = (
        f'            elif self.path.startswith("/api/nft_lottie"):  {m_get}\n'
        "                try:\n"
        '                    gid = dict(parse_qsl(self.path.split("?", 1)[1])).get("id", "").strip().lower()\n'
        "                except Exception:\n"
        '                    gid = ""\n'
        "                allowed = {\n"
        '                    "stellarrocket-10726",\n'
        '                    "stellarrocket-117000",\n'
        '                    "stellarrocket-68951",\n'
        "                }\n"
        "                if gid not in allowed:\n"
        '                    self._reply(404, b\'{"ok": false}\')\n'
        "                    return\n"
        "                os.makedirs(GIFT_IMG_DIR, exist_ok=True)\n"
        '                cache_path = os.path.join(GIFT_IMG_DIR, gid + ".lottie.json")\n'
        '                raw_json = b""\n'
        "                if os.path.exists(cache_path) and os.path.getsize(cache_path) > 500:\n"
        '                    with open(cache_path, "rb") as f:\n'
        "                        raw_json = f.read()\n"
        "                else:\n"
        "                    try:\n"
        "                        req = urllib.request.Request(\n"
        f'                            "{frag_gift_url}" + gid + ".lottie.json",\n'
        '                            headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},\n'
        "                        )\n"
        "                        with urllib.request.urlopen(req, timeout=20) as resp:\n"
        "                            raw_json = resp.read()\n"
        '                        if raw_json and b\'"layers"\' in raw_json:\n'
        '                            with open(cache_path, "wb") as f:\n'
        "                                f.write(raw_json)\n"
        "                    except Exception as le:\n"
        '                        print("nft_lottie GET error:", gid, le)\n'
        '                if raw_json and b\'"layers"\' in raw_json:\n'
        '                    self._reply(200, raw_json, "application/json; charset=utf-8")\n'
        "                else:\n"
        '                    self._reply(502, b\'{"ok": false}\')\n'
        '            elif self.path.startswith("/api/giftimg"):\n'
        "                try:\n"
        '                    u = dict(parse_qsl(self.path.split("?", 1)[1])).get("u", "")\n'
        "                except Exception:\n"
        '                    u = ""\n'
        '                if not u or len(u) > 80 or not u.endswith(".webp") or not u[:-5].isalnum():\n'
        '                    self._reply(404, b\'{"ok": false}\')\n'
        "                    return\n"
        "                gp = os.path.join(GIFT_IMG_DIR, u)\n"
        "                if not os.path.exists(gp):\n"
        '                    self._reply(404, b\'{"ok": false}\')\n'
        "                    return\n"
        '                with open(gp, "rb") as f:\n'
        "                    gdata = f.read()\n"
        '                self._reply(200, gdata, "image/webp")\n'
    )
    bot_txt = bot_txt.replace(anchor, get_block + anchor, 1)
    applied.append("bot: GET /api/nft_lottie + /api/giftimg")

# 2. bot.py: выбирать самый свежий index.html между репозиторием и /data/index.html
m_html = "# v810: newest index.html"
if m_html not in bot_txt:
    old_cand = (
        '                    for r in (base, os.getcwd(), "/app", os.path.dirname(base), "/data"):\n'
    )
    if old_cand in bot_txt:
        new_cand = (
            f"                    cands = [p for p in (os.path.join(base, 'index.html'), '/data/index.html') if os.path.isfile(p)]  {m_html}\n"
            "                    found = max(cands, key=os.path.getmtime) if cands else None\n"
            "                    for r in (() if found else (base, os.getcwd(), '/app', os.path.dirname(base), '/data')):\n"
        )
        bot_txt = bot_txt.replace(old_cand, new_cand, 1)
        applied.append("bot: newest index.html selection")

# 3. bot.py: чтение TOWER_GAMES под LOCK в /api/sync
m_tw = "# v810: lock TOWER_GAMES read"
if m_tw not in bot_txt:
    old_tw = (
        "                with LOCK:\n"
        "                    online = sum(1 for p in PLAYERS.values()\n"
        '                                 if now - float(p.get("ts", 0) or 0) < ONLINE_SEC)\n'
        "                tg = TOWER_GAMES.get(uid)\n"
    )
    new_tw = (
        f"                with LOCK:  {m_tw}\n"
        "                    online = sum(1 for p in PLAYERS.values()\n"
        '                                 if now - float(p.get("ts", 0) or 0) < ONLINE_SEC)\n'
        "                    tg = dict(TOWER_GAMES[uid]) if uid in TOWER_GAMES else None\n"
    )
    if old_tw in bot_txt:
        bot_txt = bot_txt.replace(old_tw, new_tw, 1)
        applied.append("bot: lock TOWER_GAMES in /api/sync")

# 4. index.html: корректный SVG namespace в резервной ракете
if 'xmlns="http://w3.org"' in idx_txt:
    idx_txt = idx_txt.replace('xmlns="http://w3.org"', f'xmlns="{w3_svg_ns}"')
    applied.append("idx: SVG xmlns fix")

# 5. index.html: заголовок X-Init-Data в apiPost
m_hdr = "/* v810: X-Init-Data */"
if m_hdr not in idx_txt:
    old_hdr = '          headers: { "Content-Type": "application/json" },\n'
    new_hdr = (
        f"          {m_hdr}\n"
        '          headers: Object.assign({ "Content-Type": "application/json" }, payload.initData ? { "X-Init-Data": payload.initData } : {}),\n'
    )
    if old_hdr in idx_txt:
        idx_txt = idx_txt.replace(old_hdr, new_hdr, 1)
        applied.append("idx: X-Init-Data header in apiPost")

# 6. index.html: корректная обработка error === "duplicate" без ложного "Сервер недоступен"
m_dup = "/* v810: duplicate toast */"
if m_dup not in idx_txt:
    old_dup = 'toast(r && r.error === "stars" ? "Не хватает звёзд" : "Сервер недоступен", true);'
    new_dup = (
        f"{m_dup} "
        'if (r && r.error === "duplicate") { if (typeof syncToServer === "function") syncToServer(); toast("Запрос уже обработан", false); } '
        'else toast(r && r.error === "stars" ? "Не хватает звёзд" : "Сервер недоступен", true);'
    )
    if old_dup in idx_txt:
        idx_txt = idx_txt.replace(old_dup, new_dup)
        applied.append("idx: duplicate error handling")

# 7. index.html: скрытие фонового прямоугольника ty === 4 в NFT Lottie
m_bg4 = "/* v810: hide ty4 bg */"
if m_bg4 not in idx_txt:
    old_bg = (
        "    if (ly.ty === 1) {\n"
        "      const sw = Number(ly.sw || 0);\n"
        "      const sh = Number(ly.sh || 0);\n"
        "      if (sw >= compW * 0.85 && sh >= compH * 0.85) return true;\n"
        "    }\n"
    )
    new_bg = (
        old_bg
        + f"    {m_bg4}\n"
        + '    if (ly.ty === 4 && (nm.includes("card") || nm.includes("frame") || nm.includes("rect"))) return true;\n'
    )
    if old_bg in idx_txt:
        idx_txt = idx_txt.replace(old_bg, new_bg, 1)
        applied.append("idx: hide ty4 card/frame backdrop")

bot_path.write_text(bot_txt, encoding="utf-8")
idx_path.write_text(idx_txt, encoding="utf-8")

# Проверка синтаксиса Python и всех inline-скриптов JS
subprocess.run([sys.executable, "-m", "py_compile", str(bot_path)], check=True)
script_close = "<" + "/script>"
checked = 0
for attrs, body in re.findall(
    r"<script(\s[^>]*)?>(.*?)" + script_close,
    idx_txt,
    re.DOTALL | re.IGNORECASE,
):
    if re.search(r"\bsrc\s*=", attrs or "", re.IGNORECASE) or not body.strip():
        continue
    if re.search(
        r'type\s*=\s*["\']application/(?:ld\+)?json["\']',
        attrs or "",
        re.IGNORECASE,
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

print(f"OK v810 | fixes applied: {len(applied)} ({', '.join(applied) or 'already up to date'}) | js checked: {checked}")
