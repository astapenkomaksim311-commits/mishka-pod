#!/usr/bin/env python3
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def replace_once(txt: str, old: str, new: str, marker: str, label: str) -> str:
    if marker in txt:
        return txt
    count = txt.count(old)
    if count != 1:
        raise RuntimeError(f"[{label}] ожидалось 1 вхождение, найдено {count}")
    return txt.replace(old, new, 1)


def strip_comment_section(txt: str, start_tag: str, end_tag: str) -> str:
    pattern = re.escape(start_tag) + r".*?" + re.escape(end_tag) + r"\s*"
    return re.sub(pattern, "", txt, flags=re.DOTALL)


bot_path = Path("bot.py")
idx_path = Path("index.html")

bot_txt = bot_path.read_text(encoding="utf-8")
idx_txt = idx_path.read_text(encoding="utf-8")
before_bytes = len(idx_txt.encode("utf-8"))

# 1. bot.py: единое округление множителя с клиентом (round вместо floor)
bot_txt = replace_once(
    bot_txt,
    "    return math.floor(m * 100) / 100.0\n",
    "    return round(m, 2)  # v807: sync round with client\n",
    "v807: sync round with client",
    "bot: cr_mult_from_t round",
)
bot_txt = replace_once(
    bot_txt,
    "    return min(cr_mult_of(idx), math.floor(m * 100) / 100.0)\n",
    "    return min(cr_mult_of(idx), round(m, 2))  # v807: cr_mult_at round\n",
    "v807: cr_mult_at round",
    "bot: cr_mult_at round",
)

# 2. bot.py: выносим проверку zeroed2 из-под `if _ch:`
bot_txt = replace_once(
    bot_txt,
    "    if _ch:\n"
    "        save_json(PROMOS_FILE, PROMOS)\n"
    '        reset = load_json(RESET_FILE, {"zeroed2": False})\n'
    '        if not reset.get("zeroed2"):\n'
    "            for p in PLAYERS.values():\n"
    '                p["best"] = 0\n'
    '                p["seasonPts"] = 0\n'
    "        save_players()\n"
    '        save_json(RESET_FILE, {"zeroed2": True})\n'
    '        print("records reset to 0 for all players")\n',
    "    if _ch:\n"
    "        save_json(PROMOS_FILE, PROMOS)\n"
    '    reset = load_json(RESET_FILE, {"zeroed2": False})  # v807: reset check\n'
    '    if not reset.get("zeroed2"):\n'
    "        for p in PLAYERS.values():\n"
    '            p["best"] = 0\n'
    '            p["seasonPts"] = 0\n'
    "        save_players()\n"
    '        save_json(RESET_FILE, {"zeroed2": True})\n'
    '        print("records reset to 0 for all players")\n',
    "v807: reset check",
    "bot: load_all zeroed2 indent",
)

# 3. index.html: удаляем перекрытые мёртвые слои до @V800
idx_txt = strip_comment_section(
    idx_txt,
    "<!-- ===== MISHKA UPGRADES · FIX АВАТАРОК №2: без дёрганья в краше ===== -->",
    "<!-- ===== /MISHKA UPGRADES · FIX АВАТАРОК №2 ===== -->",
)
idx_txt = strip_comment_section(
    idx_txt,
    "<!-- ===== MISHKA UPGRADES · ВОЛНА 3 · КОСТИ-ДУЭЛЬ ===== -->",
    "<!-- ===== /MISHKA UPGRADES · ВОЛНА 3 ===== -->",
)
idx_txt = strip_comment_section(
    idx_txt,
    "<!-- ===== ПАКЕТ 320 · ТОЧНАЯ СЦЕНА КРАША 1-В-1 ПО ВИДЕО (ОТСЧЁТ + GO, СЕВЕРНОЕ СИЯНИЕ, ЦЕНТРАЛЬНЫЙ ПОЛЁТ, ДУГА В СОПЛО И ЗВЕЗДА-ВЗРЫВ) ===== -->",
    "<!-- ===== /ПАКЕТ 320 ===== -->",
)

# Убираем лишние пустые строки (3+ подряд -> 2)
idx_txt = re.sub(r"\n{3,}", "\n\n", idx_txt)

# 4. index.html: живое обновление множителей в видимой ленте #c8-list
idx_txt = replace_once(
    idx_txt,
    "  function paintFeedMults() {\n"
    '    if (fsm !== "FLYING" || !liveRows.length) return;\n'
    '    const cells = document.querySelectorAll(".cb-mult");\n'
    "    if (!cells.length) return;\n"
    '    const txt = "x" + liveMult.toFixed(2);'
    "    const n = Math.min(cells.length, liveRows.length);\n"
    "    for (let i = 0; i < n; i++) {\n"
    "      if (liveRows[i].cash) continue;\n"
    "      if (cells[i].textContent !== txt) cells[i].textContent = txt;\n"
    "    }\n"
    "  }\n",
    "  function paintFeedMults() { // v807: c8-list live mults\n"
    '    if (fsm !== "FLYING" || feedTab !== "round" || !liveRows.length) return;\n'
    '    const rows = document.querySelectorAll("#c8-list .c8-row");\n'
    "    if (!rows.length) return;\n"
    '    const txt = liveMult.toFixed(2) + "×";\n'
    "    const n = Math.min(rows.length, liveRows.length);\n"
    "    for (let i = 0; i < n; i++) {\n"
    "      if (liveRows[i].cash) continue;\n"
    '      const span = rows[i].querySelector("span:last-child");\n'
    "      if (span && span.textContent !== txt) span.textContent = txt;\n"
    "    }\n"
    "  }\n",
    "v807: c8-list live mults",
    "idx: paintFeedMults selector",
)

# 5. index.html: убираем дубли camScale / ensureHum после ветки взрыва
idx_txt = replace_once(
    idx_txt,
    "        ensureHum();\n"
    "        paintFeedMults();\n"
    "      }\n"
    "      camScale += (Math.min(2.6, 1 + (liveMult - 1) * 0.14) - camScale) * Math.min(1, dt * 4);\n"
    "      ensureHum();\n",
    "        ensureHum();\n"
    "        paintFeedMults();\n"
    "      } // v807: no post-boom hum\n",
    "v807: no post-boom hum",
    "idx: remove duplicate ensureHum",
)

# 6. index.html: убираем дублирующее присваивание в pollServer
idx_txt = replace_once(
    idx_txt,
    "        if (r.lastMult != null) rLastServerMult = Number(r.lastMult);\n"
    "        if (fsm === 'CRASHED' && r.lastMult != null && Number(r.lastIdx) === crashedRoundIdx) crashDisplayMult = Number(r.lastMult);\n",
    "        if (r.lastMult != null) rLastServerMult = Number(r.lastMult); // v807: dedupe\n",
    "v807: dedupe",
    "idx: dedupe crashDisplayMult in pollServer",
)

# 7. index.html: корректный SVG namespace (включая починку варианта без слэша)
svg_ns = 'xmlns="' + "http://w3.org" + '/2000/svg"'
idx_txt = idx_txt.replace('xmlns="http://w3.org"', svg_ns)
idx_txt = idx_txt.replace('xmlns="http://w3.org2000"', svg_ns)

bot_path.write_text(bot_txt, encoding="utf-8")
idx_path.write_text(idx_txt, encoding="utf-8")

after_bytes = len(idx_txt.encode("utf-8"))

# Проверка синтаксиса Python и всех inline-скриптов JS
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

print(
    f"OK v807 | index.html: {before_bytes} -> {after_bytes} B "
    f"(saved {before_bytes - after_bytes} B) | scripts checked: {checked}"
)
