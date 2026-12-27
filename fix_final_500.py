#!/usr/bin/env python3
from pathlib import Path
import py_compile
import sys

p = Path("bot.py")
lines = p.read_text(encoding="utf-8").splitlines(keepends=True)

if any('validate_init_data(self.headers.get("X-Init-Data"' in ln for ln in lines):
    print("GET /api/requests уже защищён")
    sys.exit(0)

out = []
done = False
for i, ln in enumerate(lines):
    out.append(ln)
    if not done and ln.strip() == 'elif self.path.startswith("/api/requests"):':
        body_ind = " " * (len(ln) - len(ln.lstrip(" ")) + 4)
        out.append(f'{body_ind}u_adm = validate_init_data(self.headers.get("X-Init-Data", ""))\n')
        out.append(f'{body_ind}if not u_adm or int(u_adm.get("id", 0)) != ADMIN_ID:\n')
        out.append(f'{body_ind}    self._reply(403, b\'{{"ok": false, "error": "forbidden"}}\')\n')
        out.append(f"{body_ind}    return\n")
        done = True

if not done:
    sys.exit("Не найдена строка elif self.path.startswith(\"/api/requests\"):")

p.write_text("".join(out), encoding="utf-8")
py_compile.compile(str(p), doraise=True)
print("GET /api/requests закрыт проверкой ADMIN_ID")
