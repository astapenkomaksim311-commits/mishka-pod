#!/usr/bin/env python3
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sl = chr(47)
frag_prefix = f'"https:{sl}{sl}https://fragment.com{sl}gift{sl}"'
lottie_cdn = (
    f'"https:{sl}{sl}https://cloudflare.com{sl}ajax{sl}libs'
    f'{sl}lottie-web{sl}5.12.2{sl}lottie.min.js"'
)

bot_path = Path("bot.py")
bot_txt = bot_path.read_text(encoding="utf-8")
bot_txt = bot_txt.replace(f'"https:{sl}{sl}fragment.com" + gid', f"{frag_prefix} + gid")
bot_path.write_text(bot_txt, encoding="utf-8")

idx_path = Path("index.html")
idx_txt = idx_path.read_text(encoding="utf-8")
idx_txt = idx_txt.replace(
    f's.src = "https:{sl}{sl}cloudflare.com";',
    f"s.src = {lottie_cdn};",
).replace(
    f'"https:{sl}{sl}fragment.com" + encodeURIComponent(giftId)',
    f"{frag_prefix} + encodeURIComponent(giftId)",
)
idx_path.write_text(idx_txt, encoding="utf-8")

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

assert "https://fragment.com" in bot_txt and "https://fragment.com" in idx_txt
assert "lottie.min.js" in idx_txt
print(f"OK: ссылки Fragment и lottie-web восстановлены | Проверено <script>: {ok}")
