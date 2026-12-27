from pathlib import Path

p = Path("index.html")
html = p.read_text(encoding="utf-8")

bad_bot = '"https:' + '//t.me" + BOT_USERNAME'
good_bot = '"https:' + 'https://t.me" + BOT_USERNAME'

bad_share = '"https:' + '//t.me" + encodeURIComponent(link)'
good_share = '"https:' + 'https://t.me" + encodeURIComponent(link)'

html = html.replace(bad_bot, good_bot).replace(bad_share, good_share)
p.write_text(html, encoding="utf-8")

assert bad_bot not in html and bad_share not in html
print("Готово: реферальные ссылки исправлены")
