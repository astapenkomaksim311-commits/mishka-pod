#!/usr/bin/env python3
import re
import subprocess
import sys
import tempfile
from pathlib import Path

p = Path("index.html")
if not p.exists():
    sys.exit("Файл index.html не найден рядом со скриптом")

html = p.read_text(encoding="utf-8")
m = re.search(r"/\* @V600:JS:START \*/.*?/\* @V600:JS:END \*/", html, re.DOTALL)
if not m:
    sys.exit("Не найден блок @V600:JS в index.html")

fixed = m.group(0).replace("window.state", "state")
html = html[:m.start()] + fixed + html[m.end():]
p.write_text(html, encoding="utf-8")

checked = 0
for attrs, body in re.findall(r"<script(\s[^>]*)?>(.*?)</script>", html, re.DOTALL | re.IGNORECASE):
    a = attrs or ""
    if re.search(r"\bsrc\s*=", a, re.IGNORECASE) or not body.strip():
        continue
    if re.search(r'type\s*=\s*["\']application/(?:ld\+)?json["\']', a, re.IGNORECASE):
        continue
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
        tmp.write(body)
        tmp_path = Path(tmp.name)
    try:
        subprocess.run(["node", "--check", str(tmp_path)], check=True)
        checked += 1
    finally:
        tmp_path.unlink(missing_ok=True)

print(f"Исправлено window.state -> state | Проверено <script>: {checked}")
