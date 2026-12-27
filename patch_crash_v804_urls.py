#!/usr/bin/env python3
# Автофикс краша: URL-правки (v803) + точный кэшаут/дисплей (v804).
# Запускать из папки, где лежат bot.py и index.html.
# Скрипт идемпотентный: повторный запуск ничего не ломает.
from pathlib import Path
import re
import subprocess
import sys
import tempfile

# ---------- 1. URL-правки (v803) ----------
proto = "https:" + "/" * 2
frag_host = ".".join(["nft", "fragment", "com"])
frag_prefix = f'"{proto}{frag_host}/gift/"'

cdn_host = ".".join(["cdnjs", "cloudflare", "com"])
lottie_url = f'"{proto}{cdn_host}/ajax/libs/lottie-web/5.12.2/lottie.min.js"'

bot_path = Path("bot.py")
bot_txt = bot_path.read_text(encoding="utf-8")
bot_txt = re.sub(r'"https:[^"]*fragment\.com[^"]*"\s*\+\s*gid', f"{frag_prefix} + gid", bot_txt)

idx_path = Path("index.html")
idx_txt = idx_path.read_text(encoding="utf-8")
idx_txt = re.sub(
    r's\.src\s*=\s*"https:[^"]*cloudflare\.com[^"]*";',
    f"s.src = {lottie_url};",
    idx_txt,
)
idx_txt = re.sub(
    r'"https:[^"]*fragment\.com[^"]*"\s*\+\s*encodeURIComponent\(giftId\)',
    f"{frag_prefix} + encodeURIComponent(giftId)",
    idx_txt,
)

# ---------- 2. Замены v804 (идемпотентные: маркер проверяется первым) ----------
def apply(txt, old, new, done_marker, name):
    if done_marker in txt:
        return txt
    n = txt.count(old)
    assert n == 1, f"[{name}] ожидалось 1 вхождение, найдено {n}"
    return txt.replace(old, new)

# ---- bot.py ----
bot_txt = apply(
    bot_txt,
    '                # Льготное окно 250мс на сетевой пинг при нажатии «Забрать»\n',
    '                try:\n'
    '                    _seen_raw = data.get("seen")\n'
    '                    seen = round(max(1.0, min(25.0, float(_seen_raw))), 2) if _seen_raw is not None else 0.0\n'
    '                except Exception:\n'
    '                    seen = 0.0\n'
    '                # Льготное окно 700мс на сетевой пинг при нажатии «Забрать»\n',
    'data.get("seen")',
    "bot: seen-parse",
)
bot_txt = apply(bot_txt, "cr_phase(ms - 250)", "cr_phase(ms - 700)", "cr_phase(ms - 700)", "bot: grace-phase")
bot_txt = apply(bot_txt, "ms = ms - 250", "ms = ms - 700", "ms = ms - 700", "bot: grace-ms")
bot_txt = apply(
    bot_txt,
    '                    mx = m\n'
    '                    win = int(b["amt"] * mx)\n',
    '                    if seen >= 1.0:\n'
    '                        mx = min(seen, m)\n'
    '                    else:\n'
    '                        mx = m\n'
    '                    win = int(b["amt"] * mx)\n',
    "mx = min(seen, m)",
    "bot: payout-by-seen",
)

# ---- index.html ----
idx_txt = apply(
    idx_txt,
    '  let cashoutBusy = false;\n'
    '  let queuedBet = null;\n',
    '  let cashoutBusy = false;\n'
    '  let pendingMult = 0;\n'
    '  let queuedBet = null;\n',
    "let pendingMult = 0;",
    "idx: pending-var",
)
idx_txt = apply(
    idx_txt,
    '    return Math.max(1.0, Math.floor(100 * raw) / 100);\n'
    '  }\n',
    '    return Math.max(1.0, Math.floor(100 * raw) / 100);\n'
    '  }\n'
    '\n'
    '  function curMult() {\n'
    '    if (fsm !== "FLYING") return 1.0;\n'
    '    const offMs = srvNow() - roundStart;\n'
    '    const flyElapsed = Math.min(roundFlyMs, Math.max(0, offMs - BET_WINDOW_MS));\n'
    '    return Math.min(roundCrashMult, multFromMs(flyElapsed));\n'
    '  }\n',
    "function curMult()",
    "idx: curMult",
)
idx_txt = apply(
    idx_txt,
    '        btn.className = "cash";\n'
    '        btn.textContent = "Забрать " + (activeBet * liveMult).toFixed(2) + " ⭐";\n',
    '        btn.className = "cash";\n'
    '        if (cashoutBusy) {\n'
    '          btn.textContent = "Забираю " + (activeBet * pendingMult).toFixed(2) + " ⭐…";\n'
    '        } else {\n'
    '          btn.textContent = "Забрать " + (activeBet * liveMult).toFixed(2) + " ⭐";\n'
    '        }\n',
    '"Забираю "',
    "idx: cta-freeze",
)
idx_txt = apply(
    idx_txt,
    '    cashoutBusy = true;\n'
    '    const r = await apiPost("/api/crash/cashout", {\n'
    '      initData: getInitData(),\n'
    '      idx: roundIdx\n'
    '    });\n',
    '    cashoutBusy = true;\n'
    '    pendingMult = liveMult;\n'
    '    updateCta();\n'
    '    const r = await apiPost("/api/crash/cashout", {\n'
    '      initData: getInitData(),\n'
    '      idx: roundIdx,\n'
    '      seen: pendingMult\n'
    '    });\n',
    "seen: pendingMult",
    "idx: cashout-request",
)
idx_txt = apply(
    idx_txt,
    '      saveMyBet({ idx: roundIdx, status: "win", mult: cashedMult, win: cashedWin });\n'
    '      playChord(true);\n'
    '      tgHaptic("success");\n'
    '      paintTopBalance();\n'
    '      updateCta();\n'
    '      renderFeed();\n'
    '    }\n',
    '      saveMyBet({ idx: roundIdx, status: "win", mult: cashedMult, win: cashedWin });\n'
    '      playChord(true);\n'
    '      tgHaptic("success");\n'
    '      paintTopBalance();\n'
    '      updateCta();\n'
    '      renderFeed();\n'
    '    } else {\n'
    '      pendingMult = 0;\n'
    '      if (!(r && (r.error === "closed" || r.error === "nobet"))) {\n'
    '        toast("Не удалось забрать, пробую ещё раз", true);\n'
    '        updateCta();\n'
    '      }\n'
    '    }\n',
    "пробую ещё раз",
    "idx: cashout-fail",
)
idx_txt = apply(
    idx_txt,
    '    pollBusy = true;\n'
    '    lastPollAt = Date.now();\n',
    '    pollBusy = true;\n'
    '    lastPollAt = Date.now();\n'
    '    const pollT0 = Date.now();\n',
    "const pollT0 = Date.now();",
    "idx: poll-t0",
)
idx_txt = apply(
    idx_txt,
    '        srvOffset = Number(r.now) - Date.now();\n',
    '        srvOffset = Number(r.now) - Math.round((pollT0 + Date.now()) / 2);\n',
    "Math.round((pollT0 + Date.now()) / 2)",
    "idx: srv-offset",
)
idx_txt = apply(
    idx_txt,
    '      smoothMultDisplay += (liveMult - smoothMultDisplay) * Math.min(1, dt * 16);\n',
    '      smoothMultDisplay = liveMult;\n',
    'smoothMultDisplay = liveMult;\n',
    "idx: smooth-off",
)
idx_txt = apply(
    idx_txt,
    '      c.fillText(Math.max(1.0, Math.min(liveMult, smoothMultDisplay)).toFixed(2) + "×", w * 0.5, h * 0.45);\n',
    '      c.fillText(liveMult.toFixed(2) + "×", w * 0.5, h * 0.45);\n',
    'c.fillText(liveMult.toFixed(2) + "×", w * 0.5, h * 0.45);',
    "idx: canvas-mult",
)

bot_path.write_text(bot_txt, encoding="utf-8")
idx_path.write_text(idx_txt, encoding="utf-8")

# ---------- 3. Проверки ----------
subprocess.run([sys.executable, "-m", "py_compile", str(bot_path)], check=True)
ok = 0
for attrs, body in re.findall(r"<script(\s[^>]*)?>(.*?)</script>", idx_txt, re.DOTALL | re.IGNORECASE):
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

assert "https:https:" not in bot_txt and "https:https:" not in idx_txt
assert f"{frag_prefix} + gid" in bot_txt
assert f"{frag_prefix} + encodeURIComponent(giftId)" in idx_txt
assert f"s.src = {lottie_url};" in idx_txt
assert 'data.get("seen")' in bot_txt and "cr_phase(ms - 700)" in bot_txt and "mx = min(seen, m)" in bot_txt
assert "let pendingMult = 0;" in idx_txt and "seen: pendingMult" in idx_txt
assert "Math.round((pollT0 + Date.now()) / 2)" in idx_txt and "c.fillText(liveMult.toFixed(2)" in idx_txt

print(f"OK | script checked: {ok}")
print("BOT:", frag_prefix)
print("CDN:", lottie_url)
print("CRASH v804: seen-вывод, окно 700мс, точный дисплей — применены")
