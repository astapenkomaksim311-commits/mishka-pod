#!/usr/bin/env python3
import hashlib
import hmac
import sqlite3
import threading
import time
from pathlib import Path
from urllib.parse import parse_qsl


def to_units(stars: int) -> int:
    return int(round(float(stars or 0) * 100))


def verify_telegram_init_data(init_data: str, bot_token: str, max_age_sec: int = 604800):
    if not init_data or not bot_token:
        return None
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    given_hash = pairs.pop("hash", None)
    if not given_hash:
        return None
    dcs = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    calc = hmac.new(secret, dcs.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calc, given_hash):
        return None
    auth_ts = int(pairs.get("auth_date", 0) or 0)
    if auth_ts <= 0 or abs(time.time() - auth_ts) > max_age_sec:
        return None
    return pairs


def crash_proof(secret: str, round_id: str, nonce: int) -> dict:
    msg = f"{round_id}:{int(nonce)}".encode("utf-8")
    digest = hmac.new(str(secret).encode("utf-8"), msg, hashlib.sha256).hexdigest()
    commit = hashlib.sha256(digest.encode("utf-8")).hexdigest()
    return {
        "round_id": str(round_id),
        "nonce": int(nonce),
        "commit": commit,
        "proof": digest,
    }


class SafeLedger:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS accounts (
                    user_id INTEGER PRIMARY KEY,
                    balance_units INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS ledger_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    delta_units INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    req_id TEXT UNIQUE,
                    ts INTEGER NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS claims (
                    user_id INTEGER NOT NULL,
                    claim_key TEXT NOT NULL,
                    ts INTEGER NOT NULL,
                    PRIMARY KEY (user_id, claim_key)
                )
                """
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(str(self.db_path), timeout=10.0)

    def apply_delta(self, user_id: int, delta_units: int, reason: str, req_id=None) -> dict:
        uid = int(user_id)
        delta = int(delta_units)
        now = int(time.time())
        with self._lock, self._connect() as conn:
            if req_id:
                dup = conn.execute(
                    "SELECT 1 FROM ledger_log WHERE req_id = ?", (str(req_id),)
                ).fetchone()
                if dup:
                    return {"ok": True, "duplicate": True}
            conn.execute(
                "INSERT OR IGNORE INTO accounts (user_id, balance_units) VALUES (?, 0)",
                (uid,),
            )
            row = conn.execute(
                "SELECT balance_units FROM accounts WHERE user_id = ?", (uid,)
            ).fetchone()
            cur = int(row[0]) if row else 0
            nxt = max(0, cur + delta)
            conn.execute(
                "UPDATE accounts SET balance_units = ? WHERE user_id = ?", (nxt, uid)
            )
            conn.execute(
                "INSERT INTO ledger_log (user_id, delta_units, reason, req_id, ts) VALUES (?, ?, ?, ?, ?)",
                (uid, delta, str(reason), str(req_id) if req_id else None, now),
            )
            return {"ok": True, "balance_units": nxt}

    def claim_once(self, user_id: int, claim_key: str) -> bool:
        now = int(time.time())
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                "INSERT OR IGNORE INTO claims (user_id, claim_key, ts) VALUES (?, ?, ?)",
                (int(user_id), str(claim_key), now),
            )
            return cur.rowcount == 1
