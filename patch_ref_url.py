from pathlib import Path
import re

p = Path("index.html")
html = p.read_text(encoding="utf-8")

sl = chr(47)
bot_prefix = f'"https:{sl}{sl}t.me{sl}" + BOT_USERNAME'
share_prefix = f'"https:{sl}{sl}t.me{sl}share{sl}url?url=" + encodeURIComponent(link)'

html = re.sub(r'"https:[^"]*"\s*\+\s*BOT_USERNAME', bot_prefix, html)
html = re.sub(r'"https:[^"]*"\s*\+\s*encodeURIComponent\(link\)', share_prefix, html)

p.write_text(html, encoding="utf-8")

assert "https:https:" not in html
assert bot_prefix in html and share_prefix in html
print("OK:", bot_prefix)
print("OK:", share_prefix)
