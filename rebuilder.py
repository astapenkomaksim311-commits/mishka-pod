import py_compile
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

BLUR_RULE = """/* Точечное матовое размытие поверх снятого глобального запрета #m-clean-crash-v10 */
body.m260-on #m260-topbar {
  backdrop-filter: blur(16px) saturate(140%) !important;
  -webkit-backdrop-filter: blur(16px) saturate(140%) !important;
}

body.m260-on #m260-tabbar {
  backdrop-filter: blur(18px) saturate(150%) !important;
  -webkit-backdrop-filter: blur(18px) saturate(150%) !important;
}

body.m260-on #bet-modal,
body.m260-on #ar-res,
body.m260-on #u2-win,
body.m260-on #m275-case-modal,
body.m260-on [id$="-sheet"],
body.m260-on .m260-game-card,
body.m260-on .m260-link-row,
body.m260-on .m-qwrap,
body.m260-on .m-ach,
body.m260-on .inv-card,
body.m260-on .ps-card,
body.m260-on .m-hitem {
  backdrop-filter: blur(12px) saturate(130%) !important;
  -webkit-backdrop-filter: blur(12px) saturate(130%) !important;
}
"""


def verify_js(html_text: str) -> None:
    node = shutil.which("node")
    if not node:
        return
    blocks = re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", html_text, flags=re.IGNORECASE)
    with tempfile.TemporaryDirectory() as tmp:
        for i, code in enumerate(blocks, 1):
            if not code.strip():
                continue
            f = Path(tmp) / f"s{i}.js"
            f.write_text(code, encoding="utf-8")
            res = subprocess.run([node, "--check", str(f)], capture_output=True, text=True, check=False)
            if res.returncode != 0:
                raise RuntimeError(f"Ошибка JS в блоке #{i}: {res.stderr.strip()}")
    print(f"JS проверен: {len(blocks)} блок(ов), ошибок нет")


def patch_bot(path: Path) -> None:
    if not path.is_file():
        return
    src = path.read_text(encoding="utf-8")
    fixed = src.replace(
        "        if calc != given_hash:\n            return None",
        "        if not hmac.compare_digest(calc, given_hash):\n            return None",
    )
    if fixed != src:
        path.write_text(fixed, encoding="utf-8")
    py_compile.compile(str(path), doraise=True)
    print("bot.py: синтаксис и HMAC OK")


def enable_glass_blur(html_text: str) -> str:
    updated, removed = re.subn(
        r"(<style id=\"m-clean-crash-v10\">\s*)\*,\s*\*::before,\s*\*::after\s*\{[^}]*backdrop-filter:\s*none\s*!important;[^}]*\}\s*",
        r"\1",
        html_text,
        count=1,
        flags=re.IGNORECASE,
    )
    print(f"Глобальный запрет в #m-clean-crash-v10: {'снят' if removed else 'уже снят'}")

    updated = re.sub(
        r"/\* Точечное матовое размытие поверх снятого глобального запрета #m-clean-crash-v10 \*/[\s\S]*?(?=</style>)",
        "",
        updated,
        count=1,
    )
    style_match = re.search(r"(<style id=\"m325-live-style\">[\s\S]*?)(</style>)", updated)
    if not style_match:
        raise RuntimeError("Не найден блок #m325-live-style в index.html")
    updated = (
        updated[: style_match.start(2)]
        + "\n"
        + BLUR_RULE
        + updated[style_match.start(2) :]
    )
    return updated


def main() -> None:
    root = Path(__file__).resolve().parent
    idx = root / "index.html"
    text = idx.read_text(encoding="utf-8")
    if "m260-shell" not in text:
        raise RuntimeError("В index.html отсутствует #m260-shell — исходная оболочка не тронута.")

    text = enable_glass_blur(text)
    verify_js(text)
    idx.write_text(text, encoding="utf-8")
    print(f"index.html обновлён: матовое размытие включено ({len(text)} байт)")
    patch_bot(root / "bot.py")


if __name__ == "__main__":
    main()
