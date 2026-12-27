#!/usr/bin/env python3
import datetime
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(".")
BOT_PATH = ROOT / "bot.py"
RUNTIME_PATH = ROOT / "bot_runtime_500.py"
INDEX_PATH = ROOT / "index.html"


def patch_bot(text: str) -> tuple[str, list[str]]:
    changes: list[str] = []

    cors_old = 'self.send_header("Access-Control-Allow-Headers", "Content-Type")'
    cors_new = 'self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Init-Data")'
    if cors_old in text:
        text = text.replace(cors_old, cors_new, 1)
        changes.append("добавлен X-Init-Data в Access-Control-Allow-Headers")

    req_pat = re.compile(
        r'([ \t]+)elif self\.path\.startswith\("/api/requests"\):\s*\n'
        r'\1([ \t]+)with LOCK:\s*\n'
        r'\1\2lst = list\(REQUESTS\)\s*\n'
        r'\1self\._reply\(200, json\.dumps\(\{"ok": True, "list": lst\}, ensure_ascii=False\)\.encode\("utf-8"\)\)',
    )

    def _repl_req(m: re.Match) -> str:
        ind = m.group(1)
        sub = m.group(2)
        return (
            f'{ind}elif self.path.startswith("/api/requests"):\n'
            f'{ind}{sub}u_adm = validate_init_data(self.headers.get("X-Init-Data", ""))\n'
            f'{ind}{sub}if not u_adm or int(u_adm.get("id", 0)) != ADMIN_ID:\n'
            f'{ind}{sub}{sub}self._reply(403, b\'{{"ok": false, "error": "forbidden"}}\')\n'
            f"{ind}{sub}{sub}return\n"
            f"{ind}{sub}with LOCK:\n"
            f"{ind}{sub}{sub}lst = list(REQUESTS)\n"
            f'{ind}{sub}self._reply(200, json.dumps({{"ok": True, "list": lst}}, ensure_ascii=False).encode("utf-8"))'
        )

    if 'u_adm = validate_init_data(self.headers.get("X-Init-Data", ""))' not in text:
        text, n = req_pat.subn(_repl_req, text, count=1)
        if n:
            changes.append("GET /api/requests закрыт проверкой ADMIN_ID через X-Init-Data")

    return text, changes


def patch_index(html: str) -> tuple[str, list[str]]:
    changes: list[str] = []
    hide_pat = re.compile(
        r"#menu:not\(:has\(#m260-shell\)\)\s*>\s*\*\{[^}]*\}\s*",
        re.DOTALL,
    )
    html, n = hide_pat.subn("", html, count=1)
    if n:
        changes.append("удалено правило скрытия кнопок #menu:not(:has(#m260-shell))")
    return html, changes


def check_syntax() -> int:
    py_targets = [str(BOT_PATH)]
    if RUNTIME_PATH.exists():
        py_targets.append(str(RUNTIME_PATH))
    subprocess.run([sys.executable, "-m", "py_compile", *py_targets], check=True)

    html = INDEX_PATH.read_text(encoding="utf-8")
    tags = re.findall(r"<script(\s[^>]*)?>(.*?)</script>", html, re.DOTALL | re.IGNORECASE)
    checked = 0
    for attrs, body in tags:
        a = attrs or ""
        if re.search(r"\bsrc\s*=", a, re.IGNORECASE) or not body.strip():
            continue
        if re.search(r'type\s*=\s*["\']application/(?:ld\+)?json["\']', a, re.IGNORECASE):
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
            tmp.write(body)
            tmp_js = Path(tmp.name)
        try:
            subprocess.run(["node", "--check", str(tmp_js)], check=True)
            checked += 1
        finally:
            tmp_js.unlink(missing_ok=True)
    return checked


def main() -> None:
    if not BOT_PATH.exists() or not INDEX_PATH.exists():
        sys.exit("Положи fix_final_500.py рядом с bot.py и index.html")

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = ROOT / "backups" / f"fix_final_{stamp}"
    bak.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BOT_PATH, bak / "bot.py")
    shutil.copy2(INDEX_PATH, bak / "index.html")

    old_bot = BOT_PATH.read_text(encoding="utf-8")
    old_html = INDEX_PATH.read_text(encoding="utf-8")

    try:
        new_bot, bot_changes = patch_bot(old_bot)
        new_html, html_changes = patch_index(old_html)
        BOT_PATH.write_text(new_bot, encoding="utf-8")
        INDEX_PATH.write_text(new_html, encoding="utf-8")
        checked = check_syntax()
        print("bot.py:", bot_changes or ["уже актуально"])
        print("index.html:", html_changes or ["уже актуально"])
        print(f"Проверено <script>: {checked} | Бэкап: {bak}")
    except Exception as exc:
        shutil.copy2(bak / "bot.py", BOT_PATH)
        shutil.copy2(bak / "index.html", INDEX_PATH)
        print(f"ОШИБКА, выполнен откат: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
