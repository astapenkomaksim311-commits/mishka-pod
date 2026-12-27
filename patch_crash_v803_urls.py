#!/usr/bin/env python3
from pathlib import Path
import re
import subprocess
import sys
import tempfile

proto = "https:" + "/" * 2
frag_host = ".".join(["nft", "fragment", "com"])
frag_prefix = f'"{proto}{frag_host}/gift/"'

cdn_host = ".".join(["cdnjs", "cloudflare", "com"])
lottie_url = f'"{proto}{cdn_host}/ajax/libs/lottie-web/5.12.2/lottie.min.js"'

bot_path = Path("bot.py")
bot_txt = bot_path.read_text(encoding="utf-8")
bot_txt = re.sub(r'"https:[^"]*fragment\.com[^"]*"\s*\+\s*gid', f"{frag_prefix} + gid", bot_txt)
bot_path.write_text(bot_txt, encoding="utf-8")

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

assert "https:https:" not in bot_txt and "https:https:" not in idx_txt
assert f"{frag_prefix} + gid" in bot_txt
assert f"{frag_prefix} + encodeURIComponent(giftId)" in idx_txt
assert f"s.src = {lottie_url};" in idx_txt
print(f"OK | script checked: {ok}")
print("BOT:", frag_prefix)
print("CDN:", lottie_url)
