"""Единый серверный модуль для 500 улучшений (безопасность, честность, журнал, карточки)."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import sqlite3
import tempfile
import threading
import time
import uuid
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl


def to_units(amount: Any, scale: int = 100) -> int:
    d = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return int(d * scale)


def from_units(units: int, scale: int = 100) -> str:
    return str((Decimal(int(units)) / Decimal(scale)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def verify_telegram_init_data(init_data: str, bot_token: str, max_age_sec: int = 86400) -> dict[str, str] | None:
    if not init_data or not bot_token:
        return None
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        return None
    auth_date = int(pairs.get("auth_date", "0") or 0)
    if auth_date <= 0 or abs(int(time.time()) - auth_date) > max_age_sec:
        return None
    check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    calc_hash = hmac.new(secret_key, check_string.encode("utf-8"), hashlib.sha256).hexdigest()
    return pairs if hmac.compare_digest(calc_hash, received_hash) else None


def crash_proof(epoch_secret: str, round_id: str, nonce: int) -> dict[str, Any]:
    msg = f"{round_id}:{nonce}".encode("utf-8")
    digest = hmac.new(epoch_secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()
    commit = hashlib.sha256(digest.encode("utf-8")).hexdigest()
    h = int(digest[:13], 16)
    e = 2 ** 52
    crash_point = 1.00 if (h % 33 == 0) else max(1.00, int((100 * e - h) / (e - h)) / 100.0)
    return {"round_id": round_id, "nonce": nonce, "commit": commit, "proof": digest, "crash_point": crash_point}


def tower_floor_hash(server_seed: str, round_id: str, floor: int) -> str:
    return hashlib.sha256(f"{server_seed}:{round_id}:{floor}".encode("utf-8")).hexdigest()


def atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf-8") as tmp:
        json.dump(payload, tmp, ensure_ascii=False, indent=2)
        tmp.flush()
        os.fsync(tmp.fileno())
        tmp_name = tmp.name
    os.replace(tmp_name, path)


def card_palette(multiplier: float) -> tuple[str, str]:
    if multiplier >= 15.0:
        return ("#1b1608", "#ffd466")
    if multiplier >= 5.0:
        return ("#18102b", "#a77dff")
    if multiplier >= 2.0:
        return ("#0b1f2e", "#4de2ff")
    return ("#0e1529", "#7aa2ff")


class SafeLedger:
    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=15.0, isolation_level=None)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init_schema(self) -> None:
        with self._lock, self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS accounts (
                    user_id INTEGER PRIMARY KEY,
                    balance_units INTEGER NOT NULL DEFAULT 0 CHECK (balance_units >= 0),
                    state_version INTEGER NOT NULL DEFAULT 0
                );
                CREATE TABLE IF NOT EXISTS ledger (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    req_id TEXT NOT NULL UNIQUE,
                    user_id INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    delta_units INTEGER NOT NULL,
                    before_units INTEGER NOT NULL,
                    after_units INTEGER NOT NULL,
                    created_at INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS claims (
                    user_id INTEGER NOT NULL,
                    claim_key TEXT NOT NULL,
                    created_at INTEGER NOT NULL,
                    PRIMARY KEY (user_id, claim_key)
                );
                CREATE TABLE IF NOT EXISTS channel_posts (
                    event_key TEXT PRIMARY KEY,
                    posted_at INTEGER NOT NULL
                );
                """
            )

    def apply_delta(self, user_id: int, delta_units: int, reason: str, req_id: str | None = None) -> dict[str, Any]:
        rid = req_id or uuid.uuid4().hex
        now = int(time.time())
        with self._lock, self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                dup = conn.execute(
                    "SELECT before_units, after_units, delta_units FROM ledger WHERE req_id = ?",
                    (rid,),
                ).fetchone()
                if dup:
                    conn.execute("COMMIT")
                    return {"ok": True, "idempotent": True, "before": dup[0], "after": dup[1], "delta": dup[2]}
                conn.execute("INSERT OR IGNORE INTO accounts (user_id, balance_units) VALUES (?, 0)", (user_id,))
                row = conn.execute(
                    "SELECT balance_units FROM accounts WHERE user_id = ?",
                    (user_id,),
                ).fetchone()
                before = int(row[0])
                after = before + int(delta_units)
                if after < 0:
                    conn.execute("ROLLBACK")
                    return {"ok": False, "code": "INSUFFICIENT_BALANCE"}
                conn.execute(
                    "UPDATE accounts SET balance_units = ?, state_version = state_version + 1 WHERE user_id = ?",
                    (after, user_id),
                )
                conn.execute(
                    """
                    INSERT INTO ledger (req_id, user_id, reason, delta_units, before_units, after_units, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (rid, user_id, reason, int(delta_units), before, after, now),
                )
                conn.execute("COMMIT")
                return {"ok": True, "idempotent": False, "before": before, "after": after, "delta": int(delta_units)}
            except Exception:
                conn.execute("ROLLBACK")
                raise

    def claim_once(self, user_id: int, claim_key: str) -> bool:
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                "INSERT OR IGNORE INTO claims (user_id, claim_key, created_at) VALUES (?, ?, ?)",
                (user_id, claim_key, int(time.time())),
            )
            return cur.rowcount == 1

    def mark_channel_post(self, event_key: str) -> bool:
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                "INSERT OR IGNORE INTO channel_posts (event_key, posted_at) VALUES (?, ?)",
                (event_key, int(time.time())),
            )
            return cur.rowcount == 1
