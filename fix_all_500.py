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
KEEP_PACK_NUMS = {320}

LEDGER_BLOCK = r'''# @FIX500:LEDGER:START
from pathlib import Path

LEDGER_500 = (
    _runtime_500.SafeLedger(Path("/data/ledger_500.db"))
    if _runtime_500 is not None
    else None
)


def _sync_ledger_balance(uid, target_stars, reason="sync", req_id=None):
    if LEDGER_500 is None:
        return True
    try:
        uid_int = int(uid)
        want_units = _runtime_500.to_units(max(0, int(target_stars or 0)))
        with LEDGER_500._lock, LEDGER_500._connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO accounts (user_id, balance_units) VALUES (?, ?)",
                (uid_int, want_units),
            )
            row = conn.execute(
                "SELECT balance_units FROM accounts WHERE user_id = ?",
                (uid_int,),
            ).fetchone()
            cur_units = int(row[0]) if row else want_units
        delta = want_units - cur_units
        if delta != 0:
            res = LEDGER_500.apply_delta(uid_int, delta, reason, req_id=req_id)
            return bool(res.get("ok"))
        return True
    except Exception as e:
        print("ledger sync error:", e)
        return True


def cr_proof_of(idx):
    if _runtime_500 is not None:
        return _runtime_500.crash_proof(CRASH_SECRET, "round_v2", int(idx))
    digest = hmac.new(
        CRASH_SECRET.encode(), f"round_v2:{idx}".encode(), hashlib.sha256
    ).hexdigest()
    return {
        "round_id": "round_v2",
        "nonce": int(idx),
        "commit": hashlib.sha256(digest.encode()).hexdigest(),
        "proof": digest,
        "crash_point": cr_mult_of(idx),
    }
# @FIX500:LEDGER:END'''

VALIDATE_INIT_BLOCK = r'''def validate_init_data(init_data):
    try:
        if _runtime_500 is not None:
            pairs = _runtime_500.verify_telegram_init_data(
                init_data, BOT_TOKEN, max_age_sec=86400 * 7
            )
            if not pairs:
                return None
            return json.loads(pairs.get("user", "{}"))
        pairs = dict(parse_qsl(init_data, keep_blank_values=True))
        given_hash = pairs.pop("hash", None)
        if not given_hash:
            return None
        dcs = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
        secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
        calc = hmac.new(secret, dcs.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calc, given_hash):
            return None
        auth_ts = int(pairs.get("auth_date", 0) or 0)
        if auth_ts <= 0 or abs(time.time() - auth_ts) > 86400 * 7:
            return None
        return json.loads(pairs.get("user", "{}"))
    except Exception:
        return None'''

BRIDGE_JS = r'''/* @A500:BRIDGE:START */
(() => {
  "use strict";
  const A = window.A500;
  if (!A || window.__a500Bridged) return;
  window.__a500Bridged = true;

  if (typeof window.toast === "function") {
    const origToast = window.toast;
    window.toast = function (msg, isErr) {
      if (isErr) A.haptic("err");
      return origToast.call(this, msg, isErr);
    };
  }

  if (typeof window.haptic === "function") {
    window.haptic = function (kind) {
      A.haptic(kind || "light");
    };
  }

  if (typeof window.apiPost === "function") {
    window.apiPost = async function (ep, body) {
      const payload = Object.assign({}, body || {});
      if (!payload.reqId && /\/(bet|start|cashout|open|roll|claim|daily|wheel)$/.test(String(ep))) {
        payload.reqId = A.net.makeIdempotencyKey();
      }
      try {
        const res = await A.net.request(API + ep, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        }, 8000);
        if (res && res.error === "auth" && typeof window.toast === "function") {
          window.toast("⚠️ Ошибка авторизации: перезапусти /start", true);
        }
        return res;
      } catch (_) {
        return null;
      }
    };
  }

  if (typeof window.apiGet === "function") {
    window.apiGet = async function (ep) {
      try {
        const headers = {};
        if (String(ep).startsWith("/api/requests") && window.tg && window.tg.initData) {
          headers["X-Init-Data"] = window.tg.initData;
        }
        return await A.net.request(API + ep, { headers }, 6000);
      } catch (_) {
        return null;
      }
    };
  }
})();
/* @A500:BRIDGE:END */'''


def patch_bot(text: str) -> tuple[str, list[str]]:
    changes: list[str] = []

    text = re.sub(
        r"\n*# @FIX500:LEDGER:START.*?# @FIX500:LEDGER:END\n*",
        "\n",
        text,
        flags=re.DOTALL,
    )
    anchor = "CRASH_SECRET = _get_crash_secret()"
    if anchor in text:
        text = text.replace(anchor, f"{anchor}\n\n{LEDGER_BLOCK}\n", 1)
        changes.append("добавлены LEDGER_500, _sync_ledger_balance и cr_proof_of")

    val_pat = re.compile(
        r"def validate_init_data\(init_data\):.*?(?=\ndef\s+[a-zA-Z_])",
        re.DOTALL,
    )
    if val_pat.search(text):
        text = val_pat.sub(lambda _: VALIDATE_INIT_BLOCK + "\n\n", text, count=1)
        changes.append("validate_init_data переведена на verify_telegram_init_data")

    broken_sync = re.compile(
        r'(elif self\.path\.startswith\("/api/sync"\):\s*\n'
        r'([ \t]+)user = validate_init_data\(data\.get\("initData", ""\)\)\s*\n)'
        r'\2if not user:\s*\n'
        r'\2[ \t]+pass\s*\n'
        r'\2if MAINTENANCE and int\(user\.get\("id", 0\)\) != ADMIN_ID:\s*\n'
        r'\2[ \t]+self\._reply\(503,[^\n]+\)\s*\n'
        r'\2[ \t]+return\s*\n'
        r'\2[ \t]+self\._reply\(401,[^\n]+\)\s*\n'
        r'\2[ \t]+return',
        re.DOTALL,
    )

    def _fix_sync(m: re.Match) -> str:
        head = m.group(1)
        ind = m.group(2)
        return (
            f"{head}"
            f"{ind}if not user:\n"
            f'{ind}    self._reply(401, b\'{{"ok": false, "error": "auth"}}\')\n'
            f"{ind}    return\n"
            f'{ind}if MAINTENANCE and int(user.get("id", 0)) != ADMIN_ID:\n'
            f'{ind}    self._reply(503, json.dumps({{"ok": False, "error": "maintenance", "message": "Бот обновляется"}}, ensure_ascii=False).encode("utf-8"))\n'
            f"{ind}    return"
        )

    text, n_sync = broken_sync.subn(_fix_sync, text, count=1)
    if n_sync:
        changes.append("исправлен порядок проверки auth (401) и MAINTENANCE (503) в /api/sync")

    req_get_pat = re.compile(
        r'(elif self\.path\.startswith\("/api/requests"\):\s*\n)'
        r'([ \t]+)with LOCK:\s*\n'
        r'\2[ \t]+lst = list\(REQUESTS\)\s*\n'
        r'\2[ \t]+self\._reply\(200, json\.dumps\(\{"ok": True, "list": lst\}, ensure_ascii=False\)\.encode\("utf-8"\)\)',
        re.DOTALL,
    )

    def _fix_req_get(m: re.Match) -> str:
        head = m.group(1)
        ind = m.group(2)
        return (
            f"{head}"
            f'{ind}u_adm = validate_init_data(self.headers.get("X-Init-Data", ""))\n'
            f'{ind}if not u_adm or int(u_adm.get("id", 0)) != ADMIN_ID:\n'
            f'{ind}    self._reply(403, b\'{{"ok": false, "error": "forbidden"}}\')\n'
            f"{ind}    return\n"
            f"{ind}with LOCK:\n"
            f"{ind}    lst = list(REQUESTS)\n"
            f'{ind}self._reply(200, json.dumps({{"ok": True, "list": lst}}, ensure_ascii=False).encode("utf-8"))'
        )

    text, n_req = req_get_pat.subn(_fix_req_get, text, count=1)
    if n_req:
        changes.append("закрыт GET /api/requests проверкой ADMIN_ID через X-Init-Data")

    if 'cr_proof_of(idx)["commit"]' not in text:
        cr_ret = '"start": start, "schedule": sched}'
        if cr_ret in text:
            text = text.replace(
                cr_ret,
                '"start": start, "schedule": sched,\n'
                '            "commit": cr_proof_of(idx)["commit"],\n'
                '            "lastProof": cr_proof_of(last_idx)["proof"] if last_idx >= 0 else ""}',
                1,
            )
            changes.append("добавлены commit и lastProof в cr_state_response")

    if '_sync_ledger_balance(uid, me["stars"], reason=f"crash_bet_{idx}"' not in text:
        bet_target = 'rd[uid] = {"name": display_name(user), "amt": amt, "auto": auto, "cash": None}'
        if bet_target in text:
            text = text.replace(
                bet_target,
                bet_target + '\n                    _sync_ledger_balance(uid, me["stars"], reason=f"crash_bet_{idx}", req_id=data.get("reqId"))',
                1,
            )
            changes.append("подключена запись ставки Краша в SafeLedger")

    if '_sync_ledger_balance(uid, me["stars"], reason=f"crash_win_{idx}"' not in text:
        win_target = 'b["cash"] = mx\n                    if mx >= 1.30:'
        if win_target in text:
            text = text.replace(
                win_target,
                'b["cash"] = mx\n                    _sync_ledger_balance(uid, me["stars"], reason=f"crash_win_{idx}", req_id=data.get("reqId"))\n                    if mx >= 1.30:',
                1,
            )
            changes.append("подключена запись выигрыша Краша в SafeLedger")

    for claim_marker, claim_expr, label in (
        (
            'if me.get("dailyDay") == day:\n                        self._reply(200, b\'{"ok": false, "error": "claimed"}\')\n                        return',
            'f"daily:{day}"',
            "daily",
        ),
        (
            'if me.get("wheelDay") == day:\n                        self._reply(200, b\'{"ok": false, "error": "claimed"}\')\n                        return',
            'f"wheel:{day}"',
            "wheel",
        ),
        (
            'if aid in done:\n                        self._reply(200, json.dumps({"ok": True, "already": True, "stars": int(me.get("stars", 0) or 0)}).encode("utf-8"))\n                        return',
            'f"ach:{aid}"',
            "ach",
        ),
    ):
        guard = f"if LEDGER_500 is not None and not LEDGER_500.claim_once(int(uid), {claim_expr}):"
        if claim_marker in text and guard not in text:
            text = text.replace(
                claim_marker,
                claim_marker
                + f"\n                    {guard}\n"
                + '                        self._reply(200, b\'{"ok": false, "error": "claimed"}\')\n'
                + "                        return",
                1,
            )
            changes.append(f"добавлена идемпотентность claim_once для {label}")

    return text, changes


def patch_index(html: str) -> tuple[str, int]:
    pat = re.compile(
        r"<!--\s*=+\s*(?:MISHKA UPGRADES\s*·\s*)?ПАКЕТ\s+(\d+)[^>]*-->.*?<!--\s*=+\s*/(?:MISHKA UPGRADES\s*·\s*)?ПАКЕТ\s+\1[^>]*-->",
        re.DOTALL | re.IGNORECASE,
    )
    removed = 0

    def _repl(m: re.Match) -> str:
        nonlocal removed
        if int(m.group(1)) in KEEP_PACK_NUMS:
            return m.group(0)
        removed += 1
        return ""

    html = pat.sub(_repl, html)
    html = re.sub(
        r"\n*/\* @A500:BRIDGE:START \*/.*?/\* @A500:BRIDGE:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )
    end_marker = "/* @APPLY500:JS:END */"
    if end_marker in html:
        html = html.replace(end_marker, f"{end_marker}\n{BRIDGE_JS}", 1)
    return html, removed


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
        sys.exit("Положи fix_all_500.py рядом с bot.py и index.html")

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = ROOT / "backups" / f"fix_all_{stamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BOT_PATH, backup_dir / "bot.py")
    shutil.copy2(INDEX_PATH, backup_dir / "index.html")

    old_bot = BOT_PATH.read_text(encoding="utf-8")
    old_html = INDEX_PATH.read_text(encoding="utf-8")

    try:
        new_bot, bot_changes = patch_bot(old_bot)
        new_html, removed_packs = patch_index(old_html)
        BOT_PATH.write_text(new_bot, encoding="utf-8")
        INDEX_PATH.write_text(new_html, encoding="utf-8")
        checked_js = check_syntax()
        print("bot.py:")
        for item in bot_changes:
            print(f"  - {item}")
        print(f"index.html: удалено устаревших пакетов = {removed_packs}, проверено <script> = {checked_js}")
        print(f"Размер index.html: {len(old_html.encode('utf-8'))} -> {len(new_html.encode('utf-8'))} байт")
        print(f"Бэкап сохранён в: {backup_dir}")
    except Exception as exc:
        shutil.copy2(backup_dir / "bot.py", BOT_PATH)
        shutil.copy2(backup_dir / "index.html", INDEX_PATH)
        print(f"ОШИБКА, выполнен откат: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
