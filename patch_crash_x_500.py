#!/usr/bin/env python3
from pathlib import Path
import re
import subprocess
import sys
import tempfile

p = Path("index.html")
html = p.read_text(encoding="utf-8")

old_poll = "renderChips(r.hist||[]);"
new_poll = (
    "renderChips(r.hist||[]);"
    "if(r.lastMult!=null){"
    "if(crLastFly&&crLastFly.idx===r.lastIdx)crLastFly.mult=Number(r.lastMult);"
    "if(crBoomAnim>0&&crBoomedIdx===r.lastIdx)crBoomX=Number(r.lastMult);"
    "}"
)

if old_poll not in html:
    sys.exit("Не найдена строка renderChips(r.hist||[]);")

html = html.replace(old_poll, new_poll, 1)
html = html.replace('xmlns="http://w3.org"', 'xmlns="http://w3.org"')
p.write_text(html, encoding="utf-8")

for attrs, body in re.findall(r"<script(\s[^>]*)?>(.*?)</script>", html, re.DOTALL | re.IGNORECASE):
    if re.search(r"\bsrc\s*=", attrs or "", re.IGNORECASE) or not body.strip():
        continue
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
        tmp.write(body)
        tpath = Path(tmp.name)
    try:
        subprocess.run(["node", "--check", str(tpath)], check=True)
    finally:
        tpath.unlink(missing_ok=True)

print("crBoomX синхронизирован с r.lastMult")
