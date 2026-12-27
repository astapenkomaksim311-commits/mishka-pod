import py_compile
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

OLD_DEDUP_BLOCK = re.compile(
    r'\n[ \t]*_now_ms = int\(time\.time\(\) \* 1000\)\n'
    r'[ \t]*with LOCK:\n'
    r'[ \t]*if any\(\n'
    r'[\s\S]*?'
    r'self\._reply\(200, b\'\{"ok": true, "dedup": true\}\'\)\n'
    r'[ \t]*return',
)

EARLY_DEDUP_SNIPPET = """{indent}_now_ms = int(time.time() * 1000)
{indent}with LOCK:
{indent}    if any(
{indent}        r.get("uid") == uid
{indent}        and r.get("type") == "gift"
{indent}        and r.get("id_gift") == gid
{indent}        and (_now_ms - int(r.get("time", 0) or 0)) < 4000
{indent}        for r in REQUESTS
{indent}    ):
{indent}        self._reply(200, b'{{"ok": true, "dedup": true}}')
{indent}        return
"""

KEEP_HTML_MARKERS = ("ПАКЕТ 325", "ПАКЕТ 326", "ПАКЕТ 328")
SUPERSEDED_PACKS = ("321", "322", "323", "324", "327")
JUNK_PATTERNS = (
    "*.bak",
    "*.tmp",
    "*.orig",
    "*.swp",
    "*.swo",
    "*.pyc",
    "*.pyo",
    "*.log",
    ".DS_Store",
    "Thumbs.db",
    "maintenance.json",
)
JUNK_DIRS = ("__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".cache")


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


def dedup_tagged_blocks(html_text: str, tag: str) -> str:
    pattern = re.compile(
        rf"<{tag}\b[^>]*\bid=(['\"])([^'\"]+)\1[^>]*>[\s\S]*?</{tag}>",
        flags=re.IGNORECASE,
    )
    last_span: dict[str, tuple[int, int]] = {}
    matches = list(pattern.finditer(html_text))
    for m in matches:
        last_span[m.group(2)] = m.span()
    keep_spans = set(last_span.values())
    out: list[str] = []
    pos = 0
    for m in matches:
        if m.span() not in keep_spans:
            out.append(html_text[pos : m.start()])
            pos = m.end()
    out.append(html_text[pos:])
    return "".join(out)


def strip_css_comments(html_text: str) -> str:
    def _clean_style(m: re.Match[str]) -> str:
        inner = re.sub(r"/\*[\s\S]*?\*/", "", m.group(2))
        inner = re.sub(r"[ \t]+$", "", inner, flags=re.MULTILINE)
        inner = re.sub(r"\n{2,}", "\n", inner).strip()
        if not inner:
            return ""
        return f"{m.group(1)}\n{inner}\n{m.group(3)}"

    return re.sub(
        r"(<style\b[^>]*>)([\s\S]*?)(</style>)",
        _clean_style,
        html_text,
        flags=re.IGNORECASE,
    )


def strip_html_comments(html_text: str) -> str:
    def _repl(m: re.Match[str]) -> str:
        raw = m.group(0)
        if any(k in raw for k in KEEP_HTML_MARKERS):
            return raw
        return ""

    return re.sub(r"<!--[\s\S]*?-->", _repl, html_text)


def clean_html(path: Path) -> None:
    src = path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    if "m260-shell" not in src:
        raise RuntimeError("В index.html отсутствует #m260-shell — файл не тронут.")
    before = len(src)

    updated = src
    for num in SUPERSEDED_PACKS:
        updated = re.sub(
            rf"<!-- ===== ПАКЕТ {num}[\s\S]*?<!-- ===== /ПАКЕТ {num} ===== -->\s*",
            "",
            updated,
        )

    updated = dedup_tagged_blocks(updated, "style")
    updated = dedup_tagged_blocks(updated, "script")
    updated = strip_css_comments(updated)
    updated = strip_html_comments(updated)
    updated = re.sub(r"<style\b[^>]*>\s*</style>\s*", "", updated, flags=re.IGNORECASE)
    updated = re.sub(r"<script\b[^>]*>\s*</script>\s*", "", updated, flags=re.IGNORECASE)
    updated = re.sub(r"[ \t]+$", "", updated, flags=re.MULTILINE)
    updated = re.sub(r"\n{3,}", "\n\n", updated).strip() + "\n"

    verify_js(updated)
    path.write_text(updated, encoding="utf-8")
    print(f"index.html очищен: {before} -> {len(updated)} байт (удалено {before - len(updated)} байт)")


def patch_and_clean_bot(path: Path) -> None:
    if not path.is_file():
        return
    src = path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    before = len(src)

    src = OLD_DEDUP_BLOCK.sub("", src)
    inv_match = re.search(r"^([ \t]+)inv\.remove\(gid\)", src, flags=re.MULTILINE)
    if inv_match:
        indent = inv_match.group(1)
        src = src[: inv_match.start()] + EARLY_DEDUP_SNIPPET.format(indent=indent) + src[inv_match.start() :]
        print("bot.py: проверка dedup поставлена строго до inv.remove(gid)")
    else:
        print("bot.py: строка inv.remove(gid) не найдена — проверь вручную")

    cleaned_lines: list[str] = []
    for line in src.split("\n"):
        stripped = line.strip()
        if (
            stripped.startswith("#")
            and not stripped.startswith("#!")
            and "M326" not in stripped
        ):
            continue
        cleaned_lines.append(line.rstrip(" \t"))

    out = "\n".join(cleaned_lines)
    out = re.sub(r"\n{3,}", "\n\n", out).strip() + "\n"
    path.write_text(out, encoding="utf-8")
    py_compile.compile(str(path), doraise=True)
    print(f"bot.py очищен и проверен: {before} -> {len(out)} байт (удалено {before - len(out)} байт)")


def remove_repo_junk(root: Path) -> None:
    removed = 0
    for pattern in JUNK_PATTERNS:
        for item in root.rglob(pattern):
            if ".git" in item.parts:
                continue
            item.unlink(missing_ok=True)
            removed += 1

    for dname in JUNK_DIRS:
        for d in list(root.rglob(dname)):
            if ".git" not in d.parts and d.is_dir():
                shutil.rmtree(d, ignore_errors=True)
                removed += 1

    dup_wf = root / ".github" / "workflows" / ".github"
    if dup_wf.is_dir():
        shutil.rmtree(dup_wf, ignore_errors=True)
        removed += 1

    print(f"Удалено лишних файлов и папок в репозитории: {removed}")


def main() -> None:
    root = Path(__file__).resolve().parent
    clean_html(root / "index.html")
    patch_and_clean_bot(root / "bot.py")
    remove_repo_junk(root)


if __name__ == "__main__":
    main()
