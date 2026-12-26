import py_compile
import re
import shutil
from pathlib import Path

AMVERA_SINGLETON = """meta:
  environment: python
  toolchain:
    name: pip
    version: 3.11
build:
  requirementsPath: requirements.txt
  useCache: true
run:
  scriptName: bot.py
  command: null
  persistenceMount: /data
  containerPort: 8080
  russianTrustedCa: false
  singleton: true
  zeroDowntime: false
"""

def backup_once(path: Path) -> None:
    bak = path.with_suffix(path.suffix + ".bak")
    if not bak.exists():
        shutil.copy2(path, bak)

def find_index_file(root: Path) -> Path | None:
    for name in ("index.html", "index.html.txt"):
        candidate = root / name
        if candidate.is_file():
            return candidate
    return None

def fix_index(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    original = text
    notes: list[str] = []

    replacements = [
        (
            '"https://t.me" + botName + "?start="',
            '"https://t.me" + botName + "?start="',
            "исправлен слэш в реф-ссылке (botName)",
        ),
        (
            '"https://t.me" + encodeURIComponent(url) + "&text="',
            '"https://t.me" + encodeURIComponent(url) + "&text="',
            "исправлен URL шаринга (Пакет 262)",
        ),
        (
            '"https://t.me" + encodeURIComponent(shareUrl) + "&text="',
            '"https://t.me" + encodeURIComponent(shareUrl) + "&text="',
            "исправлен URL шаринга (Пакет 265)",
        ),
    ]

    for old, new, label in replacements:
        count = text.count(old)
        if count:
            text = text.replace(old, new)
            notes.append(f"{label} ({count} шт.)")

    opens = len(re.findall(r"<script\b", text, flags=re.IGNORECASE))
    closes = len(re.findall(r"</script>", text, flags=re.IGNORECASE))
    if opens != closes:
        notes.append(f"ВНИМАНИЕ: не совпадает число <script> ({opens}) и </script> ({closes})")

    if text != original:
        backup_once(path)
        path.write_text(text, encoding="utf-8")
    return notes

def fix_bot(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    original = text
    notes: list[str] = []

    old_hmac = "        if calc != given_hash:\n            return None"
    new_hmac = "        if not hmac.compare_digest(calc, given_hash):\n            return None"
    if old_hmac in text:
        text = text.replace(old_hmac, new_hmac, 1)
        notes.append("заменено сравнение хэша initData на hmac.compare_digest")

    old_reset = (
        "    if _ch:\n"
        "        save_json(PROMOS_FILE, PROMOS)\n"
        '        reset = load_json(RESET_FILE, {"zeroed2": False})\n'
        '        if not reset.get("zeroed2"):\n'
        "            for p in PLAYERS.values():\n"
        '                p["best"] = 0\n'
        '                p["seasonPts"] = 0\n'
        "        save_players()\n"
        '        save_json(RESET_FILE, {"zeroed2": True})\n'
        '        print("records reset to 0 for all players")'
    )
    new_reset = (
        "    if _ch:\n"
        "        save_json(PROMOS_FILE, PROMOS)\n"
        '    reset = load_json(RESET_FILE, {"zeroed2": False})\n'
        '    if not reset.get("zeroed2"):\n'
        "        for p in PLAYERS.values():\n"
        '            p["best"] = 0\n'
        '            p["seasonPts"] = 0\n'
        "        save_players()\n"
        '        save_json(RESET_FILE, {"zeroed2": True})\n'
        '        print("records reset to 0 for all players")'
    )
    if old_reset in text:
        text = text.replace(old_reset, new_reset, 1)
        notes.append("исправлен отступ одноразового сброса RESET_FILE в load_all()")

    if text != original:
        backup_once(path)
        path.write_text(text, encoding="utf-8")

    try:
        py_compile.compile(str(path), doraise=True)
        notes.append("синтаксис bot.py проверен (py_compile OK)")
    except py_compile.PyCompileError as exc:
        notes.append(f"ОШИБКА СИНТАКСИСА в bot.py: {exc}")

    return notes

def fix_amvera(path: Path) -> list[str]:
    if not path.is_file():
        path.write_text(AMVERA_SINGLETON, encoding="utf-8")
        return ["создан amvera.yml с singleton: true"]
    current = path.read_text(encoding="utf-8")
    if "singleton: true" not in current:
        backup_once(path)
        path.write_text(AMVERA_SINGLETON, encoding="utf-8")
        return ["обновлён amvera.yml до конфигурации singleton: true"]
    return ["amvera.yml уже использует singleton: true"]

def main() -> None:
    root = Path(__file__).resolve().parent

    idx = find_index_file(root)
    if idx:
        print(f"[{idx.name}]")
        for note in fix_index(idx) or ["правок не потребовалось"]:
            print(" -", note)
    else:
        print("[index.html] файл не найден рядом со скриптом")

    bot_py = root / "bot.py"
    if bot_py.is_file():
        print("[bot.py]")
        for note in fix_bot(bot_py):
            print(" -", note)
    else:
        print("[bot.py] файл не найден рядом со скриптом")

    print("[amvera.yml]")
    for note in fix_amvera(root / "amvera.yml"):
        print(" -", note)

if __name__ == "__main__":
    main()
