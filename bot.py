import hashlib
import hmac
import html
import io
import json
import math
import os
import random
import threading
import time
import traceback
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl

import telebot
from PIL import Image, ImageDraw, ImageFont
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ.get("ADMIN_ID", "8834515141"))
APP_SHORT_NAME = os.environ.get("APP_SHORT_NAME", "app")
BOT_USERNAME = os.environ.get("BOT_USERNAME", "MishkaRunGame_bot").lstrip("@")
PUBLIC_URL = os.environ.get("PUBLIC_URL", "https://amvera.tech").rstrip("/")

TOPUP_MIN = 1
TOPUP_MAX = 500
WD_MIN = 50
WD_MAX = 1000
SEASON_PRIZES = [50, 15, 10, 5, 5, 3, 3, 3, 3, 3]

ARENA_MIN = 10
ARENA_MAX = 500
ARENA_WAIT = 20
ARENA_SHOW = 7
ARENA_FEE = 0.05
ARENA_MAXP = 4

CRASH_EPOCH = 1767225600000
CRASH_BET_MS = 10000
CRASH_SPEED_K = 0.085
CRASH_AUTO_MAX = 24.99
CRASH_MIN_AMT = 1
CRASH_MAX_AMT = 500

TOWER_FLOORS = 9
TOWER_BET_MIN = 1
TOWER_BET_MAX = 500
TOWER_MULTS = [2.55, 7.65, 22.95, 68.85, 206.55, 619.65, 1858.95, 5576.85, 16730.55]

MINES_GRIDS = {3: 9, 5: 25, 7: 49}
MINES_BET_MIN = 1
MINES_BET_MAX = 500
MINES_EDGE = 0.94

UPG_MIN = 1
UPG_MAX = 100
UPG_EDGE = 0.92

DICE_MIN = 1
DICE_MAX = 100
DICE_PAYOUT = 2.0
DICE_WIN_CHANCE = 0.48

PASS_PRICE = 150
REF_JOIN_BONUS = 10
REF_NEWBIE_BONUS = 5
REF_PERCENT = 0.05
ONLINE_SEC = 180

PLAYERS_FILE = "/data/players.json"
REQUESTS_FILE = "/data/requests.json"
SEASON_FILE = "/data/season.json"
PROMOS_FILE = "/data/promos.json"
WD_HISTORY_FILE = "/data/wd_history.json"
LIVE_WINS_FILE = "/data/live_wins.json"
WIN_FEED_FILE = "/data/feed.json"
QUESTS_FILE = "/data/quests.json"
MAINT_FILE = "/data/maintenance.json"
CRASH_SECRET_FILE = "/data/crash_secret.txt"
GIFT_IMG_DIR = "/data/gift_imgs"

AVATAR_IDS = ["snow", "star", "bear", "gift", "rocket", "crown", "fire", "gem", "santa", "tree"]
VALID_THEMES = ("aurora", "cloud", "neon")

UPGRADE_GIFTS = {
    "5170233102089322756": {"name": "Полярный мишка", "price": 18, "emoji": "🐻‍❄️"},
    "5170145012310081615": {"name": "Ледяное сердце", "price": 18, "emoji": "🩵"},
    "5168103777563050263": {"name": "Кристалл розы", "price": 30, "emoji": "🌹"},
    "5170250947678437525": {"name": "Неон-бокс", "price": 30, "emoji": "🎁"},
    "5170144170496491616": {"name": "Снежный торт", "price": 60, "emoji": "🎂"},
    "6028601630662853006": {"name": "Искра севера", "price": 60, "emoji": "🍾"},
    "5170314324215857265": {"name": "Букет сияния", "price": 60, "emoji": "💐"},
    "5170564780938756245": {"name": "Полярная ракета", "price": 60, "emoji": "🚀"},
    "5170690322832818290": {"name": "Кольцо орбиты", "price": 120, "emoji": "💍"},
    "5168043875654172773": {"name": "Кубок полюса", "price": 120, "emoji": "🏆"},
    "5170521118301225164": {"name": "Аврора-алмаз", "price": 120, "emoji": "💎"},
}

GIFT_CATALOG = {
    "tg15": {"name": "Мишка", "price": 15},
    "tg25": {"name": "Снежок", "price": 25},
    "tg50": {"name": "Ёлочка", "price": 50},
    "tg75": {"name": "Маяк", "price": 75},
    "tg100": {"name": "Мишка XL", "price": 100},
    "tg150": {"name": "Ракета", "price": 150},
    "tg250": {"name": "Корона севера", "price": 250},
    "tg500": {"name": "Легенда неба", "price": 500},
}

CASE_DEFS = {
    "daily": {
        "name": "Ежедневный бокс",
        "price": 0,
        "group": "free",
        "odds": [(0.35, 1), (0.28, 3), (0.18, 5), (0.10, 10), (0.05, 25), (0.03, 50), (0.01, 150)],
    },
    "spark": {
        "name": "Искра",
        "price": 25,
        "group": "stars",
        "odds": [(0.46, 0), (0.28, 5), (0.13, 12), (0.06, 25), (0.04, 50), (0.02, 120), (0.007, 300), (0.003, 1000)],
    },
    "cloud": {
        "name": "Облако",
        "price": 50,
        "group": "stars",
        "odds": [(0.48, 0), (0.26, 15), (0.13, 30), (0.06, 60), (0.04, 120), (0.02, 250), (0.008, 600), (0.002, 1500)],
    },
    "orbit": {
        "name": "Орбита",
        "price": 100,
        "group": "stars",
        "odds": [(0.50, 0), (0.25, 25), (0.11, 55), (0.06, 110), (0.04, 220), (0.028, 450), (0.01, 1000), (0.002, 2500)],
    },
    "aurora": {
        "name": "Сияние",
        "price": 250,
        "group": "stars",
        "odds": [(0.52, 0), (0.24, 60), (0.11, 140), (0.06, 280), (0.04, 550), (0.02, 1200), (0.008, 2500), (0.002, 6000)],
    },
    "zenith": {
        "name": "Зенит",
        "price": 500,
        "group": "stars",
        "odds": [(0.54, 0), (0.22, 110), (0.11, 260), (0.06, 520), (0.04, 1050), (0.02, 2200), (0.008, 5000), (0.002, 15000)],
    },
    "polar": {
        "name": "Полюс",
        "price": 1000,
        "group": "stars",
        "odds": [(0.55, 0), (0.22, 250), (0.11, 550), (0.06, 1100), (0.04, 2200), (0.015, 5000), (0.005, 20000)],
    },
}

PASS_LEVELS = [
    {"lvl": 1, "free": {"type": "stars", "val": 2, "label": "2 ⭐"}, "royal": {"type": "stars", "val": 10, "label": "10 ⭐"}},
    {"lvl": 2, "free": {"type": "stars", "val": 2, "label": "2 ⭐"}, "royal": {"type": "stars", "val": 12, "label": "12 ⭐"}},
    {"lvl": 3, "free": {"type": "stars", "val": 3, "label": "3 ⭐"}, "royal": {"type": "stars", "val": 15, "label": "15 ⭐"}},
    {"lvl": 4, "free": {"type": "stars", "val": 3, "label": "3 ⭐"}, "royal": {"type": "stars", "val": 18, "label": "18 ⭐"}},
    {"lvl": 5, "free": {"type": "stars", "val": 5, "label": "5 ⭐"}, "royal": {"type": "gift", "gid": "5170145012310081615", "label": "Ледяное сердце 🩵"}},
    {"lvl": 6, "free": {"type": "stars", "val": 3, "label": "3 ⭐"}, "royal": {"type": "stars", "val": 15, "label": "15 ⭐"}},
    {"lvl": 7, "free": {"type": "stars", "val": 4, "label": "4 ⭐"}, "royal": {"type": "stars", "val": 20, "label": "20 ⭐"}},
    {"lvl": 8, "free": {"type": "stars", "val": 4, "label": "4 ⭐"}, "royal": {"type": "stars", "val": 22, "label": "22 ⭐"}},
    {"lvl": 9, "free": {"type": "stars", "val": 5, "label": "5 ⭐"}, "royal": {"type": "stars", "val": 25, "label": "25 ⭐"}},
    {"lvl": 10, "free": {"type": "stars", "val": 8, "label": "8 ⭐"}, "royal": {"type": "gift", "gid": "5170144170496491616", "label": "Снежный торт 🎂"}},
    {"lvl": 11, "free": {"type": "stars", "val": 4, "label": "4 ⭐"}, "royal": {"type": "stars", "val": 25, "label": "25 ⭐"}},
    {"lvl": 12, "free": {"type": "stars", "val": 5, "label": "5 ⭐"}, "royal": {"type": "stars", "val": 30, "label": "30 ⭐"}},
    {"lvl": 13, "free": {"type": "stars", "val": 5, "label": "5 ⭐"}, "royal": {"type": "stars", "val": 35, "label": "35 ⭐"}},
    {"lvl": 14, "free": {"type": "stars", "val": 7, "label": "7 ⭐"}, "royal": {"type": "stars", "val": 40, "label": "40 ⭐"}},
    {"lvl": 15, "free": {"type": "stars", "val": 25, "label": "25 ⭐"}, "royal": {"type": "gift", "gid": "5170690322832818290", "label": "Кольцо орбиты 💍"}},
]

QUEST_POOL = [
    ("crash3", "Сделай 3 ставки в Краше", "crash", 3, 3),
    ("crashx2", "Забери ×2.00 или выше в Краше", "crashx2", 1, 4),
    ("mines2", "Забери выигрыш в Минах 2 раза", "mines", 2, 4),
    ("tower2", "Забери выигрыш в Башне 2 раза", "tower", 2, 4),
    ("case1", "Открой 1 бокс", "case", 1, 3),
    ("arena1", "Сыграй раунд на Арене", "arena", 1, 3),
    ("dice1", "Выиграй дуэль в Костях", "dice", 1, 4),
]
QUEST_BONUS = 3

bot = telebot.TeleBot(BOT_TOKEN)
LOCK = threading.RLock()

PLAYERS = {}
REQUESTS = []
SEASON = {"num": "", "paid": False}
PROMOS = {}
WD_HISTORY = []
LIVE_WINS = []
WIN_FEED = {"id": 0, "title": ""}
CRASH_BETS = {}
TOWER_GAMES = {}
MINES_GAMES = {}
QUESTS_MEM = {}
ARENA = {"round": None, "last": None, "n": 0}
GIFT_MARKET = {"list": [], "ts": 0}
GIFT_MARKET_LOCK = threading.Lock()
_PLAYERS_DIRTY = False


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, obj):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception as e:
        print("save error:", path, e)


def save_players(immediate=False):
    global _PLAYERS_DIRTY
    if immediate:
        _PLAYERS_DIRTY = False
        save_json(PLAYERS_FILE, PLAYERS)
    else:
        _PLAYERS_DIRTY = True


def _players_flush_loop():
    global _PLAYERS_DIRTY
    while True:
        time.sleep(1.5)
        if _PLAYERS_DIRTY:
            with LOCK:
                _PLAYERS_DIRTY = False
                snap = dict(PLAYERS)
            save_json(PLAYERS_FILE, snap)


def week_num():
    return time.strftime("%G-%V", time.gmtime(time.time() + 3 * 3600))


def msk_day(offset_days=0):
    return time.strftime("%Y-%m-%d", time.gmtime(time.time() + 3 * 3600 + offset_days * 86400))


def esc(s):
    return html.escape(str(s or ""), quote=False)


def display_name(u):
    if not u:
        return "Игрок"
    uname = u.get("username") if isinstance(u, dict) else getattr(u, "username", "")
    fname = u.get("first_name") if isinstance(u, dict) else getattr(u, "first_name", "")
    return ("@" + uname.lstrip("@")) if uname else (fname or "Игрок")


def player_level(p):
    return min(50, 1 + int(p.get("turnover", 0) or 0) // 300)


def validate_init_data(init_data):
    try:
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
        return None


def _tg_api(method, payload=None):
    url = f"https://telegram.org{BOT_TOKEN}/{method}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def send_real_gift(uid, gid):
    try:
        r = _tg_api(
            "sendGift",
            {
                "gift_id": str(gid),
                "user_chat_id": int(uid),
                "text": f"От @{BOT_USERNAME} ✨",
            },
        )
        return bool(r.get("ok"))
    except Exception as e:
        print("send_gift error:", e)
        return False


def refresh_gift_market(force=False):
    with GIFT_MARKET_LOCK:
        now = time.time()
        if not force and GIFT_MARKET["list"] and now - GIFT_MARKET["ts"] < 600:
            return GIFT_MARKET["list"]
        try:
            res = _tg_api("getAvailableGifts")
            if not res.get("ok"):
                raise RuntimeError(str(res.get("description")))
            items = []
            for g in (res.get("result") or {}).get("gifts") or []:
                gid = str(g.get("id") or "")
                tg_price = int(g.get("star_count", 0) or 0)
                if not gid or tg_price <= 0:
                    continue
                up = UPGRADE_GIFTS.get(gid)
                items.append(
                    {
                        "id": gid,
                        "name": up["name"] if up else f"Подарок #{gid[-4:]}",
                        "emoji": up["emoji"] if up else "🎁",
                        "tg": tg_price,
                        "price": int(math.ceil(tg_price * 1.20)),
                        "left": int(g.get("remaining_count", 0) or 0),
                        "total": int(g.get("total_count", 0) or 0),
                    }
                )
            items.sort(key=lambda x: x["price"])
            if items:
                GIFT_MARKET["list"] = items
                GIFT_MARKET["ts"] = now
        except Exception as e:
            print("gift market error:", e)
        if not GIFT_MARKET["list"]:
            GIFT_MARKET["list"] = [
                {
                    "id": gid,
                    "name": info["name"],
                    "emoji": info["emoji"],
                    "tg": info["price"],
                    "price": info["price"],
                    "left": 0,
                    "total": 0,
                }
                for gid, info in sorted(UPGRADE_GIFTS.items(), key=lambda kv: kv[1]["price"])
            ]
        return GIFT_MARKET["list"]


def ensure_player(user, ref_code=""):
    uid = str(user.get("id", ""))
    if not uid:
        return None
    wk = week_num()
    with LOCK:
        p = PLAYERS.get(uid)
        if not p:
            clean_ref = str(ref_code or "").strip()
            valid_ref = clean_ref if (clean_ref.isdigit() and clean_ref != uid and clean_ref in PLAYERS) else ""
            p = {
                "id": uid,
                "username": (user.get("username") or "").lstrip("@"),
                "name": user.get("first_name") or "Игрок",
                "stars": 0,
                "turnover": 0,
                "best": 0,
                "inv": [],
                "avatar": "bear",
                "theme": "aurora",
                "hideNick": False,
                "hideBal": False,
                "passUntil": 0,
                "passWeek": wk,
                "passXp": 0.0,
                "passClaimFree": [],
                "passClaimRoyal": [],
                "refBy": valid_ref,
                "refPaid": False,
                "refCount": 0,
                "refEarned": 0.0,
                "dailyBoxDay": "",
                "dailyDay": "",
                "dailyStreak": 0,
                "wheelDay": "",
                "seasonNum": wk,
                "seasonPts": 0,
                "ts": time.time(),
            }
            PLAYERS[uid] = p
            save_players()
        else:
            if user.get("username") is not None:
                p["username"] = (user.get("username") or "").lstrip("@")
            if user.get("first_name"):
                p["name"] = user.get("first_name")
            p["ts"] = time.time()
        return p


def activate_ref_if_needed(uid):
    """Начисляет реферальную награду один раз после первого реального действия игрока."""
    uid = str(uid)
    inv_id = ""
    friend_name = "Игрок"
    with LOCK:
        p = PLAYERS.get(uid)
        if not p or p.get("refPaid"):
            return
        ref_id = str(p.get("refBy") or "")
        if not ref_id or ref_id == uid or ref_id not in PLAYERS:
            p["refPaid"] = True
            return
        p["refPaid"] = True
        p["stars"] = int(p.get("stars", 0) or 0) + REF_NEWBIE_BONUS
        inv = PLAYERS[ref_id]
        inv["stars"] = int(inv.get("stars", 0) or 0) + REF_JOIN_BONUS
        inv["refCount"] = int(inv.get("refCount", 0) or 0) + 1
        inv["refEarned"] = round(float(inv.get("refEarned", 0) or 0) + REF_JOIN_BONUS, 2)
        inv_id = ref_id
        friend_name = p.get("name") or "Игрок"
        save_players()
    try:
        bot.send_message(
            int(inv_id),
            f"✨ Друг <b>{esc(friend_name)}</b> сыграл первую игру! Тебе начислено <b>+{REF_JOIN_BONUS} ⭐</b> и {int(REF_PERCENT * 100)}% с пополнений.",
            parse_mode="HTML",
        )
        bot.send_message(
            int(uid),
            f"🎁 Приветственный бонус по приглашению активирован: <b>+{REF_NEWBIE_BONUS} ⭐</b>!",
            parse_mode="HTML",
        )
    except Exception:
        pass


def reward_ref_deposit(uid, stars_amount, friend_name):
    uid = str(uid)
    bonus = int(math.floor(int(stars_amount) * REF_PERCENT))
    if bonus < 1:
        return
    with LOCK:
        p = PLAYERS.get(uid)
        ref_id = str(p.get("refBy") or "") if p else ""
        if not ref_id or ref_id == uid or ref_id not in PLAYERS:
            return
        inv = PLAYERS[ref_id]
        inv["stars"] = int(inv.get("stars", 0) or 0) + bonus
        inv["refEarned"] = round(float(inv.get("refEarned", 0) or 0) + bonus, 2)
        save_players()
    try:
        bot.send_message(
            int(ref_id),
            f"💎 Реферал {esc(friend_name)} пополнил баланс — тебе начислено <b>+{bonus} ⭐</b>.",
            parse_mode="HTML",
        )
    except Exception:
        pass


def add_turnover(uid, amount):
    amt = max(0, int(amount or 0))
    if amt <= 0:
        return
    wk = week_num()
    with LOCK:
        p = PLAYERS.get(str(uid))
        if not p:
            return
        p["turnover"] = int(p.get("turnover", 0) or 0) + amt
        if p.get("seasonNum") != wk:
            p["seasonNum"] = wk
            p["seasonPts"] = 0
        p["seasonPts"] = int(p.get("seasonPts", 0) or 0) + amt
        save_players()


def push_live_win(kind, label, icon, uid=""):
    now = time.time()
    with LOCK:
        p = PLAYERS.get(str(uid)) or {}
        who = "Стример" if p.get("hideNick") else (p.get("name") or "Игрок")
        rec = {
            "id": f"{int(now * 1000)}_{random.randint(100, 999)}",
            "kind": kind,
            "label": str(label),
            "icon": str(icon),
            "who": str(who)[:16],
            "ts": now,
        }
        LIVE_WINS.append(rec)
        if len(LIVE_WINS) > 24:
            LIVE_WINS[:] = LIVE_WINS[-24:]
        save_json(LIVE_WINS_FILE, LIVE_WINS)


def _pass_req_xp(lvl):
    return 0 if lvl <= 0 else 100 + (int(lvl) - 1) * 200


def _pass_calc_lvl(xp):
    xp = float(xp or 0)
    cur = 0
    for item in PASS_LEVELS:
        if xp >= _pass_req_xp(item["lvl"]):
            cur = item["lvl"]
        else:
            break
    return cur


def _pass_ensure(p):
    wk = week_num()
    if p.get("passWeek") != wk:
        p["passWeek"] = wk
        p["passXp"] = 0.0
        p["passClaimFree"] = []
        p["passClaimRoyal"] = []
    p.setdefault("passXp", 0.0)
    p.setdefault("passClaimFree", [])
    p.setdefault("passClaimRoyal", [])


def _pass_is_royal(p):
    return int(p.get("passUntil", 0) or 0) > int(time.time() * 1000)


def _pass_add_xp(uid, base_xp):
    raw = float(base_xp or 0)
    if raw <= 0 or math.isnan(raw) or math.isinf(raw):
        return
    with LOCK:
        p = PLAYERS.get(str(uid))
        if not p:
            return
        _pass_ensure(p)
        mult = 1.25 if _pass_is_royal(p) else 1.0
        max_xp = float(_pass_req_xp(len(PASS_LEVELS)))
        p["passXp"] = round(min(max_xp, float(p.get("passXp", 0) or 0) + min(125.0, raw * mult)), 2)
        save_players()


def _quests_today(uid):
    day = msk_day()
    uid = str(uid)
    st = QUESTS_MEM.get(uid)
    if st and st.get("day") == day:
        return st
    seed = int(hashlib.md5(f"{day}|{uid}".encode("utf-8")).hexdigest()[:8], 16)
    picks = random.Random(seed).sample(QUEST_POOL, 3)
    st = {
        "day": day,
        "qs": [
            {"id": q[0], "txt": q[1], "kind": q[2], "goal": q[3], "rew": q[4], "prog": 0, "done": False}
            for q in picks
        ],
        "bonus": False,
    }
    QUESTS_MEM[uid] = st
    return st


def qprog(uid, kind, val=1):
    uid = str(uid)
    with LOCK:
        st = _quests_today(uid)
        changed = False
        for q in st["qs"]:
            if q["done"] or q["kind"] != kind:
                continue
            q["prog"] = min(q["goal"], q["prog"] + int(val))
            changed = True
            if q["prog"] >= q["goal"]:
                q["done"] = True
                p = PLAYERS.get(uid)
                if p:
                    p["stars"] = int(p.get("stars", 0) or 0) + int(q["rew"])
        if changed:
            if all(q["done"] for q in st["qs"]) and not st.get("bonus"):
                st["bonus"] = True
                p = PLAYERS.get(uid)
                if p:
                    p["stars"] = int(p.get("stars", 0) or 0) + QUEST_BONUS
            save_json(QUESTS_FILE, QUESTS_MEM)
            save_players()


def _get_crash_secret():
    try:
        if os.path.exists(CRASH_SECRET_FILE):
            with open(CRASH_SECRET_FILE, "r", encoding="utf-8") as f:
                s = f.read().strip()
                if len(s) >= 16:
                    return s
        s = os.urandom(32).hex()
        os.makedirs("/data", exist_ok=True)
        with open(CRASH_SECRET_FILE, "w", encoding="utf-8") as f:
            f.write(s)
        return s
    except Exception:
        return hashlib.sha256(BOT_TOKEN.encode()).hexdigest()


CRASH_SECRET = _get_crash_secret()
CRASH_BANDS = [
    (0.120, 1.01, 1.05),
    (0.600, 1.06, 1.50),
    (0.800, 1.51, 2.00),
    (0.900, 2.01, 3.00),
    (0.955, 3.01, 5.00),
    (0.980, 5.01, 8.00),
    (0.992, 8.01, 12.00),
    (0.998, 12.01, 18.00),
    (1.000, 18.01, 25.00),
]
_CR_MULT_CACHE = {}
CRASH_ANCHOR = {"idx": None, "start": 0}


def cr_mult_of(idx):
    if idx in _CR_MULT_CACHE:
        return _CR_MULT_CACHE[idx]
    digest = hmac.new(CRASH_SECRET.encode(), f"aurora_crash:{idx}".encode(), hashlib.sha256).hexdigest()
    r = int(digest[:12], 16) / float(0x1000000000000)
    prev = 0.0
    res = 1.01
    for top, lo, hi in CRASH_BANDS:
        if r < top:
            cnt = int(round((hi - lo) * 100)) + 1
            frac = (r - prev) / (top - prev) if top > prev else 0.0
            res = round(lo + min(int(frac * cnt), cnt - 1) * 0.01, 2)
            break
        prev = top
    if len(_CR_MULT_CACHE) > 500:
        _CR_MULT_CACHE.clear()
    _CR_MULT_CACHE[idx] = res
    return res


def cr_mult_from_t(t_ms):
    m = math.exp(CRASH_SPEED_K * (max(0.0, t_ms) / 1000.0))
    return 25.0 if m >= 25.0 else math.floor((m + 1e-9) * 100) / 100.0


def cr_fly_ms(m):
    if m <= 1.01:
        return 350
    if m >= 25.0:
        return int(math.log(25.0) / CRASH_SPEED_K * 1000)
    return int(math.log(max(1.01, float(m))) / CRASH_SPEED_K * 1000)


def cr_round_dur(idx):
    return CRASH_BET_MS + cr_fly_ms(cr_mult_of(idx))


def cr_anchor(ms):
    if CRASH_ANCHOR["idx"] is not None and ms >= CRASH_ANCHOR["start"] - 2000:
        idx = CRASH_ANCHOR["idx"]
        start = CRASH_ANCHOR["start"]
    else:
        idx = int((ms - CRASH_EPOCH) / (CRASH_BET_MS + 20000))
        start = CRASH_EPOCH + idx * (CRASH_BET_MS + 20000)
    while start > ms:
        idx -= 1
        start -= cr_round_dur(idx)
    while ms >= start + cr_round_dur(idx):
        start += cr_round_dur(idx)
        idx += 1
    CRASH_ANCHOR["idx"] = idx
    CRASH_ANCHOR["start"] = start
    return idx, start


def cr_phase(ms):
    idx, start = cr_anchor(ms)
    off = ms - start
    fly = cr_fly_ms(cr_mult_of(idx))
    if off < CRASH_BET_MS:
        return idx, "bet", off, CRASH_BET_MS - off
    return idx, "fly", off - CRASH_BET_MS, CRASH_BET_MS + fly - off


def cr_settle_auto(idx, ms):
    with LOCK:
        rd = CRASH_BETS.get(idx)
        if not rd:
            return
        _, start = cr_anchor(ms)
        t_fly = (ms - start) - CRASH_BET_MS
        if t_fly < 0:
            return
        cap = cr_mult_of(idx)
        changed = False
        for uid, b in rd.items():
            auto = b.get("auto")
            if b.get("cash") is not None or not auto or auto > cap:
                continue
            if t_fly >= cr_fly_ms(auto):
                mx = round(float(auto), 2)
                win = int(b["amt"] * mx)
                p = PLAYERS.get(uid)
                if p:
                    p["stars"] = int(p.get("stars", 0) or 0) + win
                    p["ts"] = time.time()
                b["cash"] = mx
                if mx >= 2.0:
                    qprog(uid, "crashx2", 1)
                _pass_add_xp(uid, b["amt"] * 0.2)
                push_live_win("stars", f"+{win} ⭐", "🚀", uid)
                changed = True
        if changed:
            save_players()


def crash_auto_loop():
    while True:
        try:
            ms = int(time.time() * 1000)
            idx, ph, _, _ = cr_phase(ms)
            if ph == "fly":
                cr_settle_auto(idx, ms)
        except Exception:
            pass
        time.sleep(0.1)


def cr_state_response(user, ms):
    idx, ph, t_off, left = cr_phase(ms)
    _, start = cr_anchor(ms)
    if ph == "fly":
        cr_settle_auto(idx, ms)
        mult = min(cr_mult_of(idx), cr_mult_from_t(t_off))
    else:
        mult = 1.0
    sched = []
    s_idx, s_start = idx, start
    for _ in range(6):
        m2 = cr_mult_of(s_idx)
        fly2 = cr_fly_ms(m2)
        past = ms >= (s_start + CRASH_BET_MS + fly2)
        sched.append({"idx": s_idx, "start": s_start, "fly": fly2, "mult": m2 if past else 25.0})
        s_start += CRASH_BET_MS + fly2
        s_idx += 1
    with LOCK:
        rd = dict(CRASH_BETS.get(idx, {}))
        online = sum(1 for p in PLAYERS.values() if time.time() - float(p.get("ts", 0) or 0) < ONLINE_SEC)
    bets = []
    for uid, b in rd.items():
        p = PLAYERS.get(uid) or {}
        bets.append(
            {
                "uid": uid,
                "name": "Стример" if p.get("hideNick") else (b.get("name") or "Игрок"),
                "avatar": p.get("avatar") or "bear",
                "lvl": player_level(p),
                "amt": b["amt"],
                "cash": bool(b.get("cash")),
                "mult": float(b["cash"]) if b.get("cash") else (mult if ph == "fly" else 0.0),
            }
        )
    my = None
    wallet = None
    if user:
        uid = str(user.get("id", ""))
        b = rd.get(uid)
        if b:
            my = {
                "amt": b["amt"],
                "auto": b.get("auto"),
                "cash": bool(b.get("cash")),
                "mult": float(b["cash"]) if b.get("cash") else (mult if ph == "fly" else 0.0),
            }
        p = PLAYERS.get(uid)
        if p:
            wallet = int(p.get("stars", 0) or 0)
    hist = [cr_mult_of(idx - 1 - k) for k in range(18) if idx - 1 - k >= 0]
    return {
        "ok": True,
        "now": ms,
        "idx": idx,
        "phase": ph,
        "left": left,
        "mult": mult,
        "bets": bets,
        "me": my,
        "wallet": wallet,
        "hist": hist,
        "online": online,
        "schedule": sched,
    }


def tw_safe(seed, floor):
    return int(hashlib.sha256(f"{seed}:{floor}".encode()).hexdigest()[:12], 16) % 3


def mines_mult(cells, mines_cnt, opened):
    if opened <= 0:
        return 1.0
    prob = 1.0
    for i in range(opened):
        prob *= (cells - mines_cnt - i) / float(cells - i)
    if prob <= 0:
        return 1.0
    return round(max(1.02, MINES_EDGE / prob), 2)


def mines_layout(seed, cells, mines_cnt):
    rng = random.Random(int(hashlib.sha256(seed.encode()).hexdigest()[:16], 16))
    return sorted(rng.sample(range(cells), mines_cnt))


def case_roll(case_id):
    odds = CASE_DEFS[case_id]["odds"]
    r = random.random()
    acc = 0.0
    for w, val in odds:
        acc += w
        if r <= acc:
            return val
    return 0


def arena_new_round():
    ARENA["n"] += 1
    seed = f"arena:{int(time.time() * 1000)}:{os.urandom(8).hex()}"
    return {
        "id": ARENA["n"],
        "seed": seed,
        "hash": hashlib.sha256(seed.encode()).hexdigest(),
        "phase": "countdown",
        "started": None,
        "players": [],
        "finished": 0,
        "result": None,
    }


def arena_draw(rnd):
    total = sum(pl["stake"] for pl in rnd["players"])
    if not rnd["players"] or total <= 0:
        rnd["phase"] = "finished"
        rnd["finished"] = time.time()
        return
    ticket = int(hashlib.sha256(f"{rnd['seed']}:draw".encode()).hexdigest()[:12], 16) % total
    acc = 0
    winner = rnd["players"][0]
    for pl in rnd["players"]:
        acc += pl["stake"]
        if ticket < acc:
            winner = pl
            break
    win = int(total * (1.0 - ARENA_FEE))
    mult = round(win / max(1, winner["stake"]), 2)
    wp = PLAYERS.get(winner["uid"])
    if wp:
        wp["stars"] = int(wp.get("stars", 0) or 0) + win
    for pl in rnd["players"]:
        _pass_add_xp(pl["uid"], pl["stake"] * 0.2)
    shown_name = "Стример" if (wp and wp.get("hideNick")) else winner["name"]
    rnd["phase"] = "finished"
    rnd["finished"] = time.time()
    rnd["result"] = {
        "uid": winner["uid"],
        "name": shown_name,
        "avatar": winner["avatar"],
        "win": win,
        "mult": mult,
        "chance": round(100.0 * winner["stake"] / total, 2),
        "hash": rnd["hash"],
        "seed": rnd["seed"],
    }
    ARENA["last"] = rnd["result"]
    push_live_win("stars", f"+{win} ⭐", "🏟", winner["uid"])
    save_players()


def arena_loop():
    while True:
        try:
            with LOCK:
                r = ARENA.get("round")
                if r:
                    now = time.time()
                    if r["phase"] == "countdown":
                        if len(r["players"]) >= 2 and not r.get("started"):
                            r["started"] = now
                        if r.get("started") and now - r["started"] >= ARENA_WAIT:
                            arena_draw(r)
                    elif r["phase"] == "finished" and now - r["finished"] >= ARENA_SHOW:
                        ARENA["round"] = None
        except Exception:
            pass
        time.sleep(0.1)


def arena_state_payload(user):
    now = time.time()
    uid = str(user.get("id", "")) if user else ""
    with LOCK:
        r = ARENA.get("round")
        rnd = None
        if r:
            total = sum(pl["stake"] for pl in r["players"])
            left = None
            if r["phase"] == "countdown" and r.get("started"):
                left = max(0, int(ARENA_WAIT - (now - r["started"])))
            elif r["phase"] == "finished":
                left = max(0, int(ARENA_SHOW - (now - r["finished"])))
            rnd = {
                "id": r["id"],
                "phase": r["phase"],
                "left": left,
                "hash": r["hash"],
                "total": total,
                "maxp": ARENA_MAXP,
                "result": r["result"] if r["phase"] == "finished" else None,
                "players": [
                    {
                        "uid": pl["uid"],
                        "name": "Стример" if (PLAYERS.get(pl["uid"]) or {}).get("hideNick") else pl["name"],
                        "avatar": pl["avatar"],
                        "stake": pl["stake"],
                        "chance": round(100.0 * pl["stake"] / total, 2) if total else 0,
                    }
                    for pl in r["players"]
                ],
            }
        p = PLAYERS.get(uid)
        return {
            "ok": True,
            "round": rnd,
            "last": ARENA.get("last"),
            "stars": int(p.get("stars", 0) or 0) if p else None,
        }


def add_request(req):
    req["time"] = int(time.time() * 1000)
    req["id"] = f"{req.get('uid')}_{req['time']}"
    with LOCK:
        REQUESTS.append(req)
        save_json(REQUESTS_FILE, REQUESTS)
    return req["id"]


def remove_request(rid):
    with LOCK:
        REQUESTS[:] = [r for r in REQUESTS if r.get("id") != rid]
        save_json(REQUESTS_FILE, REQUESTS)


def log_withdraw(uid, name, amount):
    with LOCK:
        WD_HISTORY.append({"uid": str(uid), "name": str(name or ""), "n": int(amount or 0), "t": int(time.time())})
        if len(WD_HISTORY) > 1000:
            WD_HISTORY[:] = WD_HISTORY[-1000:]
        save_json(WD_HISTORY_FILE, WD_HISTORY)


def notify_admin_request(req):
    try:
        kb = InlineKeyboardMarkup()
        uid = str(req.get("uid") or "")
        if req.get("type") == "stars":
            n = int(req.get("n", 0) or 0)
            kb.add(
                InlineKeyboardButton("✅ Выплачено", callback_data=f"wd_ok_{uid}_{n}"),
                InlineKeyboardButton("❌ Отклонить", callback_data=f"wd_no_{uid}_{n}"),
            )
            text = f"💸 Заявка на вывод: <b>{n} ⭐</b>\nИгрок: {esc(req.get('name'))} ({uid})"
        else:
            gift = esc(req.get("gift") or "Подарок")
            kb.add(
                InlineKeyboardButton("🎁 Выдать авто", callback_data=f"gft_auto_{uid}"),
                InlineKeyboardButton("❌ Отклонить", callback_data=f"gft_no_{uid}"),
            )
            text = f"🎁 Заявка на подарок: <b>{gift}</b>\nИгрок: {esc(req.get('name'))} ({uid})"
        bot.send_message(ADMIN_ID, text, parse_mode="HTML", reply_markup=kb)
    except Exception as e:
        print("notify admin error:", e)


def ensure_season():
    global SEASON
    wk = week_num()
    with LOCK:
        if SEASON.get("num") == wk:
            return
        prev = SEASON.get("num", "")
        if prev:
            ranked = [
                (uid, int(p.get("seasonPts", 0) or 0))
                for uid, p in PLAYERS.items()
                if p.get("seasonNum") == prev and int(p.get("seasonPts", 0) or 0) > 0
            ]
            ranked.sort(key=lambda x: x[1], reverse=True)
            for idx, (uid, _) in enumerate(ranked[: len(SEASON_PRIZES)]):
                PLAYERS[uid]["stars"] = int(PLAYERS[uid].get("stars", 0) or 0) + SEASON_PRIZES[idx]
            save_players()
        SEASON = {"num": wk, "paid": True}
        for p in PLAYERS.values():
            p["seasonNum"] = wk
            p["seasonPts"] = 0
        save_json(SEASON_FILE, SEASON)


def load_all():
    global PLAYERS, REQUESTS, SEASON, PROMOS, WD_HISTORY, LIVE_WINS, WIN_FEED
    PLAYERS = load_json(PLAYERS_FILE, {})
    REQUESTS = load_json(REQUESTS_FILE, [])
    SEASON = load_json(SEASON_FILE, {"num": "", "paid": False})
    PROMOS = load_json(PROMOS_FILE, {})
    WD_HISTORY = load_json(WD_HISTORY_FILE, [])
    LIVE_WINS = load_json(LIVE_WINS_FILE, [])
    WIN_FEED = load_json(WIN_FEED_FILE, {"id": 0, "title": ""})
    saved_q = load_json(QUESTS_FILE, {})
    if isinstance(saved_q, dict):
        QUESTS_MEM.update(saved_q)
    if "AURORA2027" not in PROMOS:
        PROMOS["AURORA2027"] = {"uses": 100, "used": [], "reward": 25}
        save_json(PROMOS_FILE, PROMOS)


def render_win_card(title, player_name, bet, mult, win):
    img = Image.new("RGB", (960, 520), "#0a1126")
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([24, 24, 936, 496], radius=32, fill="#111c3a", outline="#7dd3fc", width=4)
    f_big = ImageFont.load_default()
    draw.text((64, 72), f"{title} · @{BOT_USERNAME}", fill="#bae6fd", font=f_big)
    draw.text((64, 150), f"Player: {player_name}", fill="#f8fafc", font=f_big)
    draw.text((64, 220), f"Bet: {bet} Stars   Mult: x{mult:.2f}   Win: +{win} Stars", fill="#fef08a", font=f_big)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def publish_feed(title, player_name, bet, mult, win):
    cid = WIN_FEED.get("id")
    if not cid or win < 25:
        return

    def _send():
        try:
            card = render_win_card(title, player_name, bet, mult, win)
            bot.send_photo(
                int(cid),
                card,
                caption=f"✨ <b>{esc(player_name)}</b> забрал <b>+{win} ⭐</b> (×{mult:.2f}) в «{esc(title)}»",
                parse_mode="HTML",
            )
        except Exception:
            pass

    threading.Thread(target=_send, daemon=True).start()


class ApiHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 15

    def _reply(self, code, body, ctype="application/json; charset=utf-8"):
        raw = body if isinstance(body, (bytes, bytearray)) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        if "text/html" in ctype:
            self.send_header("Cache-Control", "no-store, max-age=0")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self._reply(204, b"")

    def do_GET(self):
        try:
            if self.path.startswith("/api/config"):
                self._reply(
                    200,
                    {
                        "ok": True,
                        "bot": BOT_USERNAME,
                        "limits": {
                            "topupMin": TOPUP_MIN,
                            "topupMax": TOPUP_MAX,
                            "wdMin": WD_MIN,
                            "wdMax": WD_MAX,
                            "crashMin": CRASH_MIN_AMT,
                            "crashMax": CRASH_MAX_AMT,
                            "towerMin": TOWER_BET_MIN,
                            "towerMax": TOWER_BET_MAX,
                            "minesMin": MINES_BET_MIN,
                            "minesMax": MINES_BET_MAX,
                            "arenaMin": ARENA_MIN,
                            "arenaMax": ARENA_MAX,
                            "upgMin": UPG_MIN,
                            "upgMax": UPG_MAX,
                            "diceMin": DICE_MIN,
                            "diceMax": DICE_MAX,
                        },
                        "cases": [
                            {"id": cid, "name": cfg["name"], "price": cfg["price"], "group": cfg["group"]}
                            for cid, cfg in CASE_DEFS.items()
                        ],
                        "upgradeGifts": [
                            {"id": gid, "name": g["name"], "price": g["price"], "emoji": g["emoji"]}
                            for gid, g in UPGRADE_GIFTS.items()
                        ],
                    },
                )
            elif self.path.startswith("/api/live_wins"):
                with LOCK:
                    items = list(LIVE_WINS[-20:])
                self._reply(200, {"ok": True, "items": items})
            elif self.path.startswith("/api/leaderboard"):
                ensure_season()
                now = time.time()
                with LOCK:
                    all_p = [dict(p) for p in PLAYERS.values()]
                all_p.sort(key=lambda p: (int(p.get("seasonPts", 0) or 0), int(p.get("turnover", 0) or 0)), reverse=True)
                top = [
                    {
                        "id": p["id"],
                        "name": "Стример" if p.get("hideNick") else (p.get("name") or "Игрок"),
                        "turnover": int(p.get("seasonPts", 0) or 0),
                        "wallet": None if p.get("hideBal") else int(p.get("stars", 0) or 0),
                        "avatar": p.get("avatar") or "bear",
                        "lvl": player_level(p),
                        "online": (now - float(p.get("ts", 0) or 0)) < ONLINE_SEC,
                    }
                    for p in all_p[:100]
                ]
                self._reply(
                    200,
                    {
                        "ok": True,
                        "week": SEASON.get("num", ""),
                        "online": sum(1 for x in top if x["online"]),
                        "total": len(all_p),
                        "top": top,
                    },
                )
            else:
                base = os.path.dirname(os.path.abspath(__file__))
                for candidate in ("/data/index.html", os.path.join(base, "index.html"), os.path.join(os.getcwd(), "index.html")):
                    if os.path.isfile(candidate):
                        with open(candidate, "rb") as f:
                            self._reply(200, f.read(), "text/html; charset=utf-8")
                            return
                self._reply(404, b"index.html not found", "text/plain; charset=utf-8")
        except Exception as e:
            print("GET error:", e)
            self._reply(500, {"ok": False})

    def do_POST(self):
        try:
            length = min(int(self.headers.get("Content-Length", 0) or 0), 1024 * 1024)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                data = json.loads(raw)
            except Exception:
                data = {}

            user = validate_init_data(data.get("initData", ""))
            if not user:
                self._reply(401, {"ok": False, "error": "auth"})
                return
            uid = str(user.get("id", ""))
            me = ensure_player(user)

            if self.path.startswith("/api/sync"):
                with LOCK:
                    if data.get("avatar") in AVATAR_IDS:
                        me["avatar"] = data["avatar"]
                    if data.get("theme") in VALID_THEMES:
                        me["theme"] = data["theme"]
                    if "hideNick" in data:
                        me["hideNick"] = bool(data["hideNick"])
                    if "hideBal" in data:
                        me["hideBal"] = bool(data["hideBal"])
                    save_players()
                    out = {
                        "id": me["id"],
                        "name": me["name"],
                        "stars": int(me.get("stars", 0) or 0),
                        "turnover": int(me.get("turnover", 0) or 0),
                        "inv": list(me.get("inv", []) or []),
                        "avatar": me.get("avatar") or "bear",
                        "theme": me.get("theme") or "aurora",
                        "hideNick": bool(me.get("hideNick")),
                        "hideBal": bool(me.get("hideBal")),
                        "level": player_level(me),
                        "passXp": float(me.get("passXp", 0) or 0),
                        "dailyStreak": int(me.get("dailyStreak", 0) or 0),
                        "dailyBoxReady": me.get("dailyBoxDay") != msk_day(),
                        "wheelReady": me.get("wheelDay") != msk_day(),
                        "dailyReady": me.get("dailyDay") != msk_day(),
                        "isAdmin": int(uid) == ADMIN_ID,
                    }
                self._reply(200, {"ok": True, "you": out})

            elif self.path.startswith("/api/case/open"):
                cid = str(data.get("tier") or "spark")
                demo = bool(data.get("demo"))
                cfg = CASE_DEFS.get(cid)
                if not cfg:
                    self._reply(200, {"ok": False, "error": "tier"})
                    return
                price = int(cfg["price"])
                today = msk_day()
                with LOCK:
                    if not demo:
                        if cid == "daily":
                            if me.get("dailyBoxDay") == today:
                                self._reply(200, {"ok": False, "error": "cooldown"})
                                return
                            me["dailyBoxDay"] = today
                        else:
                            if int(me.get("stars", 0) or 0) < price:
                                self._reply(200, {"ok": False, "error": "stars"})
                                return
                            me["stars"] = int(me.get("stars", 0) or 0) - price
                            add_turnover(uid, price)
                            _pass_add_xp(uid, price * 0.2)
                    win = case_roll(cid)
                    if not demo and win > 0:
                        me["stars"] = int(me.get("stars", 0) or 0) + win
                        push_live_win("stars", f"+{win} ⭐", "🎁", uid)
                    save_players(immediate=True)
                    stars = int(me.get("stars", 0) or 0)
                if not demo:
                    activate_ref_if_needed(uid)
                    qprog(uid, "case", 1)
                strip = [random.choice([v for _, v in cfg["odds"]]) for _ in range(36)]
                strip[28] = win
                self._reply(
                    200,
                    {
                        "ok": True,
                        "demo": demo,
                        "win": win,
                        "stars": stars,
                        "strip": strip,
                        "winIdx": 28,
                        "odds": [{"v": v, "p": round(w * 100, 2)} for w, v in cfg["odds"]],
                    },
                )

            elif self.path.startswith("/api/upgrade/roll"):
                try:
                    stake = int(data.get("stake") or 0)
                except Exception:
                    stake = 0
                gid = str(data.get("gift_id") or "")
                gift = UPGRADE_GIFTS.get(gid)
                if not gift or stake < UPG_MIN or stake > UPG_MAX:
                    self._reply(200, {"ok": False, "error": "range"})
                    return
                with LOCK:
                    if int(me.get("stars", 0) or 0) < stake:
                        self._reply(200, {"ok": False, "error": "stars"})
                        return
                    chance = min(0.95, max(0.01, (stake / float(gift["price"])) * UPG_EDGE))
                    seed = os.urandom(8).hex()
                    roll = (
                        int(hashlib.sha256(f"{uid}:{time.time_ns()}:{seed}".encode()).hexdigest()[:12], 16)
                        % 1000000
                    ) / 1000000.0
                    win = roll < chance
                    me["stars"] = int(me.get("stars", 0) or 0) - stake
                    if win:
                        me.setdefault("inv", []).append(gid)
                    add_turnover(uid, stake)
                    _pass_add_xp(uid, stake * 0.2)
                    save_players(immediate=True)
                    stars = int(me.get("stars", 0) or 0)
                activate_ref_if_needed(uid)
                if win:
                    push_live_win("gift", gift["name"], gift["emoji"], uid)
                self._reply(
                    200,
                    {
                        "ok": True,
                        "win": win,
                        "chance": round(chance * 100, 2),
                        "gift": {"id": gid, "name": gift["name"], "emoji": gift["emoji"], "price": gift["price"]},
                        "stars": stars,
                        "seed": seed,
                        "hash": hashlib.sha256(seed.encode()).hexdigest(),
                    },
                )

            elif self.path.startswith("/api/inv/sell"):
                gid = str(data.get("gift_id") or "")
                with LOCK:
                    inv = me.setdefault("inv", [])
                    if gid not in inv:
                        self._reply(200, {"ok": False, "error": "nogift"})
                        return
                    price = (
                        int(UPGRADE_GIFTS[gid]["price"])
                        if gid in UPGRADE_GIFTS
                        else int((GIFT_CATALOG.get(gid) or {}).get("price", 0))
                    )
                    if price <= 0:
                        self._reply(200, {"ok": False, "error": "noprice"})
                        return
                    inv.remove(gid)
                    me["stars"] = int(me.get("stars", 0) or 0) + price
                    save_players(immediate=True)
                    self._reply(200, {"ok": True, "sold": price, "stars": int(me["stars"]), "inv": list(inv)})

            elif self.path.startswith("/api/mines/state"):
                with LOCK:
                    g = MINES_GAMES.get(uid)
                    if not g:
                        self._reply(200, {"ok": True, "game": None})
                        return
                    self._reply(
                        200,
                        {
                            "ok": True,
                            "game": {
                                "size": g["size"],
                                "mines": g["mines"],
                                "bet": g["bet"],
                                "opened": list(g["opened"]),
                                "mult": mines_mult(g["size"] * g["size"], g["mines"], len(g["opened"])),
                                "hash": g["hash"],
                            },
                        },
                    )

            elif self.path.startswith("/api/mines/start"):
                try:
                    size = int(data.get("size") or 5)
                    bet = int(data.get("bet") or 0)
                    mines_cnt = int(data.get("mines") or 3)
                except Exception:
                    size, bet, mines_cnt = 5, 0, 3
                cells = MINES_GRIDS.get(size)
                if not cells or bet < MINES_BET_MIN or bet > MINES_BET_MAX or mines_cnt < 1 or mines_cnt >= cells:
                    self._reply(200, {"ok": False, "error": "range"})
                    return
                with LOCK:
                    if uid in MINES_GAMES:
                        self._reply(200, {"ok": False, "error": "busy"})
                        return
                    if int(me.get("stars", 0) or 0) < bet:
                        self._reply(200, {"ok": False, "error": "stars"})
                        return
                    me["stars"] = int(me.get("stars", 0) or 0) - bet
                    seed = f"mines:{uid}:{time.time_ns()}:{os.urandom(8).hex()}"
                    bombs = mines_layout(seed, cells, mines_cnt)
                    ghash = hashlib.sha256(seed.encode()).hexdigest()
                    MINES_GAMES[uid] = {
                        "size": size,
                        "mines": mines_cnt,
                        "bet": bet,
                        "seed": seed,
                        "hash": ghash,
                        "bombs": bombs,
                        "opened": [],
                    }
                    add_turnover(uid, bet)
                    save_players(immediate=True)
                    stars = int(me["stars"])
                activate_ref_if_needed(uid)
                self._reply(
                    200,
                    {
                        "ok": True,
                        "stars": stars,
                        "game": {
                            "size": size,
                            "mines": mines_cnt,
                            "bet": bet,
                            "opened": [],
                            "mult": 1.0,
                            "hash": ghash,
                        },
                    },
                )

            elif self.path.startswith("/api/mines/pick"):
                try:
                    cell = int(data.get("cell", -1))
                except Exception:
                    cell = -1
                with LOCK:
                    g = MINES_GAMES.get(uid)
                    if not g:
                        self._reply(200, {"ok": False, "error": "nogame"})
                        return
                    cells = g["size"] * g["size"]
                    if cell < 0 or cell >= cells or cell in g["opened"]:
                        self._reply(200, {"ok": False, "error": "bad"})
                        return
                    if cell in g["bombs"]:
                        bombs, seed, ghash = list(g["bombs"]), g["seed"], g["hash"]
                        MINES_GAMES.pop(uid, None)
                        self._reply(200, {"ok": True, "boom": True, "bombs": bombs, "seed": seed, "hash": ghash})
                        return
                    g["opened"].append(cell)
                    mult = mines_mult(cells, g["mines"], len(g["opened"]))
                    if len(g["opened"]) >= cells - g["mines"]:
                        win = int(g["bet"] * mult)
                        me["stars"] = int(me.get("stars", 0) or 0) + win
                        bombs, seed, ghash = list(g["bombs"]), g["seed"], g["hash"]
                        MINES_GAMES.pop(uid, None)
                        qprog(uid, "mines", 1)
                        _pass_add_xp(uid, g["bet"] * 0.25)
                        push_live_win("stars", f"+{win} ⭐", "💎", uid)
                        save_players(immediate=True)
                        self._reply(
                            200,
                            {
                                "ok": True,
                                "clear": True,
                                "win": win,
                                "mult": mult,
                                "stars": int(me["stars"]),
                                "bombs": bombs,
                                "seed": seed,
                                "hash": ghash,
                            },
                        )
                        return
                    self._reply(200, {"ok": True, "opened": list(g["opened"]), "mult": mult})

            elif self.path.startswith("/api/mines/cashout"):
                with LOCK:
                    g = MINES_GAMES.get(uid)
                    if not g or not g["opened"]:
                        self._reply(200, {"ok": False, "error": "nogame"})
                        return
                    mult = mines_mult(g["size"] * g["size"], g["mines"], len(g["opened"]))
                    win = int(g["bet"] * mult)
                    me["stars"] = int(me.get("stars", 0) or 0) + win
                    bombs, seed, ghash = list(g["bombs"]), g["seed"], g["hash"]
                    MINES_GAMES.pop(uid, None)
                    qprog(uid, "mines", 1)
                    _pass_add_xp(uid, g["bet"] * 0.2)
                    push_live_win("stars", f"+{win} ⭐", "💎", uid)
                    save_players(immediate=True)
                    self._reply(
                        200,
                        {
                            "ok": True,
                            "win": win,
                            "mult": mult,
                            "stars": int(me["stars"]),
                            "bombs": bombs,
                            "seed": seed,
                            "hash": ghash,
                        },
                    )

            elif self.path.startswith("/api/crash/state"):
                ms = int(time.time() * 1000)
                cur, _ = cr_anchor(ms)
                with LOCK:
                    for k in [k for k in CRASH_BETS if k < cur - 1]:
                        CRASH_BETS.pop(k, None)
                self._reply(200, cr_state_response(user, ms))

            elif self.path.startswith("/api/crash/bet"):
                ms = int(time.time() * 1000)
                idx, ph, _, left = cr_phase(ms)
                if ph != "bet" or left < 300:
                    self._reply(200, {"ok": False, "error": "closed"})
                    return
                try:
                    amt = int(data.get("amount") or 0)
                except Exception:
                    amt = 0
                if amt < CRASH_MIN_AMT or amt > CRASH_MAX_AMT:
                    self._reply(200, {"ok": False, "error": "range"})
                    return
                auto = data.get("auto")
                if auto is not None:
                    try:
                        auto = round(max(1.10, min(CRASH_AUTO_MAX, float(auto))), 2)
                    except Exception:
                        auto = None
                with LOCK:
                    if int(me.get("stars", 0) or 0) < amt:
                        self._reply(200, {"ok": False, "error": "stars"})
                        return
                    rd = CRASH_BETS.setdefault(idx, {})
                    if uid in rd:
                        self._reply(200, {"ok": False, "error": "already"})
                        return
                    me["stars"] = int(me.get("stars", 0) or 0) - amt
                    rd[uid] = {"name": display_name(user), "amt": amt, "auto": auto, "cash": None}
                    add_turnover(uid, amt)
                    save_players()
                    stars = int(me["stars"])
                activate_ref_if_needed(uid)
                qprog(uid, "crash", 1)
                self._reply(200, {"ok": True, "stars": stars})

            elif self.path.startswith("/api/crash/cashout"):
                ms = int(time.time() * 1000)
                idx, ph, t_off, _ = cr_phase(ms)
                if ph != "fly":
                    self._reply(200, {"ok": False, "error": "closed"})
                    return
                mult = min(cr_mult_of(idx), cr_mult_from_t(t_off))
                with LOCK:
                    b = (CRASH_BETS.get(idx) or {}).get(uid)
                    if not b or b.get("cash") is not None:
                        self._reply(200, {"ok": False, "error": "nobet"})
                        return
                    win = int(b["amt"] * mult)
                    b["cash"] = mult
                    me["stars"] = int(me.get("stars", 0) or 0) + win
                    if mult >= 2.0:
                        qprog(uid, "crashx2", 1)
                    _pass_add_xp(uid, b["amt"] * 0.2)
                    push_live_win("stars", f"+{win} ⭐", "🚀", uid)
                    save_players()
                    stars = int(me["stars"])
                publish_feed("Полярный старт", display_name(user), b["amt"], mult, win)
                self._reply(200, {"ok": True, "win": win, "mult": mult, "stars": stars})

            elif self.path.startswith("/api/tower/state"):
                with LOCK:
                    g = TOWER_GAMES.get(uid)
                    self._reply(
                        200,
                        {
                            "ok": True,
                            "game": {"bet": g["bet"], "floor": g["floor"], "path": list(g["path"]), "hash": g["hash"]}
                            if g
                            else None,
                        },
                    )

            elif self.path.startswith("/api/tower/start"):
                try:
                    bet = int(data.get("bet") or 0)
                except Exception:
                    bet = 0
                if bet < TOWER_BET_MIN or bet > TOWER_BET_MAX:
                    self._reply(200, {"ok": False, "error": "range"})
                    return
                with LOCK:
                    if uid in TOWER_GAMES:
                        self._reply(200, {"ok": False, "error": "busy"})
                        return
                    if int(me.get("stars", 0) or 0) < bet:
                        self._reply(200, {"ok": False, "error": "stars"})
                        return
                    me["stars"] = int(me.get("stars", 0) or 0) - bet
                    seed = f"{uid}:{time.time_ns()}:{os.urandom(8).hex()}"
                    ghash = hashlib.sha256(seed.encode()).hexdigest()
                    TOWER_GAMES[uid] = {"bet": bet, "seed": seed, "hash": ghash, "floor": 0, "path": []}
                    add_turnover(uid, bet)
                    save_players()
                    stars = int(me["stars"])
                activate_ref_if_needed(uid)
                self._reply(
                    200,
                    {"ok": True, "stars": stars, "game": {"bet": bet, "floor": 0, "path": [], "hash": ghash}},
                )

            elif self.path.startswith("/api/tower/pick"):
                try:
                    door = int(data.get("door", -1))
                except Exception:
                    door = -1
                with LOCK:
                    g = TOWER_GAMES.get(uid)
                    if not g or door not in (0, 1, 2):
                        self._reply(200, {"ok": False, "error": "nogame"})
                        return
                    fl = int(g["floor"])
                    safe = tw_safe(g["seed"], fl)
                    if door != safe:
                        seed, ghash = g["seed"], g["hash"]
                        TOWER_GAMES.pop(uid, None)
                        self._reply(200, {"ok": True, "boom": True, "safe": safe, "seed": seed, "hash": ghash})
                        return
                    fl += 1
                    g["floor"] = fl
                    g["path"].append(door)
                    mult = TOWER_MULTS[fl - 1]
                    if fl >= TOWER_FLOORS:
                        win = int(g["bet"] * mult)
                        me["stars"] = int(me.get("stars", 0) or 0) + win
                        seed, ghash = g["seed"], g["hash"]
                        TOWER_GAMES.pop(uid, None)
                        qprog(uid, "tower", 1)
                        push_live_win("stars", f"+{win} ⭐", "🏰", uid)
                        save_players()
                        self._reply(
                            200,
                            {
                                "ok": True,
                                "top": True,
                                "mult": mult,
                                "win": win,
                                "stars": int(me["stars"]),
                                "seed": seed,
                                "hash": ghash,
                            },
                        )
                        return
                    self._reply(200, {"ok": True, "floor": fl, "mult": mult})

            elif self.path.startswith("/api/tower/cashout"):
                with LOCK:
                    g = TOWER_GAMES.get(uid)
                    if not g or int(g["floor"]) < 1:
                        self._reply(200, {"ok": False, "error": "nogame"})
                        return
                    mult = TOWER_MULTS[int(g["floor"]) - 1]
                    win = int(g["bet"] * mult)
                    me["stars"] = int(me.get("stars", 0) or 0) + win
                    seed, ghash = g["seed"], g["hash"]
                    TOWER_GAMES.pop(uid, None)
                    qprog(uid, "tower", 1)
                    push_live_win("stars", f"+{win} ⭐", "🏰", uid)
                    save_players()
                    self._reply(
                        200,
                        {"ok": True, "win": win, "mult": mult, "stars": int(me["stars"]), "seed": seed, "hash": ghash},
                    )

            elif self.path.startswith("/api/arena/state"):
                self._reply(200, arena_state_payload(user))

            elif self.path.startswith("/api/arena/bet"):
                try:
                    stake = int(data.get("stake") or 0)
                except Exception:
                    stake = 0
                if stake < ARENA_MIN or stake > ARENA_MAX:
                    self._reply(200, {"ok": False, "error": "range"})
                    return
                with LOCK:
                    if int(me.get("stars", 0) or 0) < stake:
                        self._reply(200, {"ok": False, "error": "stars"})
                        return
                    r = ARENA.get("round")
                    if r and (
                        r["phase"] != "countdown"
                        or len(r["players"]) >= ARENA_MAXP
                        or any(x["uid"] == uid for x in r["players"])
                    ):
                        self._reply(200, {"ok": False, "error": "closed"})
                        return
                    if not r:
                        r = arena_new_round()
                        ARENA["round"] = r
                    me["stars"] = int(me.get("stars", 0) or 0) - stake
                    r["players"].append(
                        {"uid": uid, "name": display_name(user), "avatar": me.get("avatar") or "bear", "stake": stake}
                    )
                    add_turnover(uid, stake)
                    save_players()
                    stars = int(me["stars"])
                activate_ref_if_needed(uid)
                qprog(uid, "arena", 1)
                self._reply(200, {"ok": True, "stars": stars})

            elif self.path.startswith("/api/arena/cancel"):
                with LOCK:
                    r = ARENA.get("round")
                    if not r or r["phase"] != "countdown":
                        self._reply(200, {"ok": False, "error": "closed"})
                        return
                    pl = next((x for x in r["players"] if x["uid"] == uid), None)
                    if not pl:
                        self._reply(200, {"ok": False, "error": "nobet"})
                        return
                    r["players"].remove(pl)
                    me["stars"] = int(me.get("stars", 0) or 0) + pl["stake"]
                    if not r["players"]:
                        ARENA["round"] = None
                    save_players()
                    self._reply(200, {"ok": True, "stars": int(me["stars"])})

            elif self.path.startswith("/api/dice"):
                try:
                    bet = int(data.get("bet") or 0)
                except Exception:
                    bet = 0
                if bet < DICE_MIN or bet > DICE_MAX:
                    self._reply(200, {"ok": False, "error": "range"})
                    return
                with LOCK:
                    if int(me.get("stars", 0) or 0) < bet:
                        self._reply(200, {"ok": False, "error": "stars"})
                        return
                    me["stars"] = int(me.get("stars", 0) or 0) - bet
                    add_turnover(uid, bet)
                    _pass_add_xp(uid, bet * 0.2)
                    won = random.random() < DICE_WIN_CHANCE
                    pairs = [(a + b, a, b) for a in range(1, 7) for b in range(1, 7)]
                    valid = [(p1, p2) for p1 in pairs for p2 in pairs if (p1[0] > p2[0] if won else p1[0] < p2[0])]
                    p_me, p_op = random.choice(valid)
                    win = int(bet * DICE_PAYOUT) if won else 0
                    if win:
                        me["stars"] = int(me.get("stars", 0) or 0) + win
                        qprog(uid, "dice", 1)
                        push_live_win("stars", f"+{win} ⭐", "🎲", uid)
                    save_players(immediate=True)
                    stars = int(me["stars"])
                activate_ref_if_needed(uid)
                self._reply(
                    200,
                    {
                        "ok": True,
                        "result": "win" if won else "lose",
                        "you": p_me[0],
                        "bot": p_op[0],
                        "myDice": [p_me[1], p_me[2]],
                        "botDice": [p_op[1], p_op[2]],
                        "win": win,
                        "stars": stars,
                    },
                )

            elif self.path.startswith("/api/bonus/daily"):
                today = msk_day()
                yday = msk_day(-1)
                with LOCK:
                    if me.get("dailyDay") == today:
                        self._reply(200, {"ok": False, "error": "claimed"})
                        return
                    streak = min(7, (int(me.get("dailyStreak", 0) or 0) + 1) if me.get("dailyDay") == yday else 1)
                    reward = 21 if streak == 7 else streak
                    me["dailyDay"] = today
                    me["dailyStreak"] = streak
                    me["stars"] = int(me.get("stars", 0) or 0) + reward
                    save_players(immediate=True)
                    self._reply(200, {"ok": True, "reward": reward, "streak": streak, "stars": int(me["stars"])})

            elif self.path.startswith("/api/bonus/wheel"):
                today = msk_day()
                sectors = [(0, 2, 20), (1, 5, 20), (2, 1, 25), (3, 10, 8), (4, 3, 15), (5, 50, 1), (6, 15, 4), (7, 5, 7)]
                with LOCK:
                    if me.get("wheelDay") == today:
                        self._reply(200, {"ok": False, "error": "claimed"})
                        return
                    r = random.random() * 100.0
                    acc = 0.0
                    idx_pick, rew = 2, 1
                    for idx_s, val_s, w_s in sectors:
                        acc += w_s
                        if r <= acc:
                            idx_pick, rew = idx_s, val_s
                            break
                    me["wheelDay"] = today
                    me["stars"] = int(me.get("stars", 0) or 0) + rew
                    save_players(immediate=True)
                    self._reply(200, {"ok": True, "idx": idx_pick, "reward": rew, "stars": int(me["stars"])})

            elif self.path.startswith("/api/quests"):
                with LOCK:
                    st = _quests_today(uid)
                    self._reply(200, {"ok": True, "qs": st["qs"], "bonus": st["bonus"], "stars": int(me.get("stars", 0) or 0)})

            elif self.path.startswith("/api/promo"):
                code = str(data.get("code") or "").strip().upper()
                with LOCK:
                    pr = PROMOS.get(code)
                    if not pr:
                        self._reply(200, {"ok": False, "error": "nocode"})
                        return
                    used = pr.setdefault("used", [])
                    if uid in used:
                        self._reply(200, {"ok": False, "error": "used"})
                        return
                    if len(used) >= int(pr.get("uses", 0) or 0):
                        self._reply(200, {"ok": False, "error": "max"})
                        return
                    used.append(uid)
                    rew = int(pr.get("reward", 0) or 0)
                    me["stars"] = int(me.get("stars", 0) or 0) + rew
                    save_json(PROMOS_FILE, PROMOS)
                    save_players(immediate=True)
                    self._reply(200, {"ok": True, "reward": rew, "stars": int(me["stars"])})

            elif self.path.startswith("/api/ref/info"):
                with LOCK:
                    friends = [
                        {
                            "name": p.get("name") or "Игрок",
                            "avatar": p.get("avatar") or "bear",
                            "lvl": player_level(p),
                            "paid": bool(p.get("refPaid")),
                        }
                        for p in PLAYERS.values()
                        if str(p.get("refBy") or "") == uid
                    ]
                    self._reply(
                        200,
                        {
                            "ok": True,
                            "link": f"https://t.me{BOT_USERNAME}?start={uid}",
                            "count": len(friends),
                            "earned": round(float(me.get("refEarned", 0) or 0), 2),
                            "joinBonus": REF_JOIN_BONUS,
                            "newbieBonus": REF_NEWBIE_BONUS,
                            "percent": int(REF_PERCENT * 100),
                            "friends": friends[-25:],
                        },
                    )

            elif self.path.startswith("/api/gifts"):
                self._reply(200, {"ok": True, "gifts": refresh_gift_market()})

            elif self.path.startswith("/api/buygift"):
                gid = str(data.get("gift") or "").removeprefix("tg_")
                items = refresh_gift_market()
                item = next((x for x in items if x["id"] == gid), None)
                if not item:
                    self._reply(200, {"ok": False, "error": "nogift"})
                    return
                price = int(item["price"])
                with LOCK:
                    if int(me.get("stars", 0) or 0) < price:
                        self._reply(200, {"ok": False, "error": "stars"})
                        return
                    me["stars"] = int(me.get("stars", 0) or 0) - price
                    save_players(immediate=True)
                    stars = int(me["stars"])
                sent = send_real_gift(uid, gid)
                if not sent:
                    req = {
                        "uid": uid,
                        "type": "gift",
                        "id_gift": gid,
                        "gift": item["name"],
                        "stars": price,
                        "name": display_name(user),
                    }
                    add_request(req)
                    notify_admin_request(req)
                self._reply(200, {"ok": True, "stars": stars, "sent": sent})

            elif self.path.startswith("/api/topup"):
                try:
                    n = int(data.get("stars") or 0)
                except Exception:
                    n = 0
                if n < TOPUP_MIN or n > TOPUP_MAX:
                    self._reply(200, {"ok": False, "error": "range"})
                    return
                link = bot.create_invoice_link(
                    provider_token="",
                    title=f"Пополнение {n} ⭐",
                    description=f"{n} звёзд для @{BOT_USERNAME}",
                    payload=f"topup_{n}",
                    currency="XTR",
                    prices=[LabeledPrice(label=f"{n} ⭐", amount=n)],
                )
                self._reply(200, {"ok": True, "invoice": link})

            elif self.path.startswith("/api/request"):
                req = dict(data.get("req") or {})
                req["uid"] = uid
                req["name"] = display_name(user)
                if req.get("type") == "stars":
                    n = int(req.get("n") or 0)
                    if n < WD_MIN or n > WD_MAX:
                        self._reply(200, {"ok": False, "error": "range"})
                        return
                    with LOCK:
                        if int(me.get("stars", 0) or 0) < n:
                            self._reply(200, {"ok": False, "error": "stars"})
                            return
                        me["stars"] = int(me.get("stars", 0) or 0) - n
                        save_players(immediate=True)
                elif req.get("type") == "gift":
                    gid = str(req.get("id") or "")
                    with LOCK:
                        inv = me.setdefault("inv", [])
                        if gid not in inv:
                            self._reply(200, {"ok": False, "error": "nogift"})
                            return
                        inv.remove(gid)
                        save_players(immediate=True)
                    req["id_gift"] = gid
                rid = add_request(req)
                notify_admin_request(req)
                self._reply(200, {"ok": True, "id": rid, "stars": int(me.get("stars", 0) or 0)})

            elif self.path.startswith("/api/requests") and not self.path.startswith("/api/requests/done"):
                if int(uid) != ADMIN_ID:
                    self._reply(403, {"ok": False, "error": "forbidden"})
                    return
                with LOCK:
                    self._reply(200, {"ok": True, "list": list(REQUESTS)})

            elif self.path.startswith("/api/requests/done"):
                if int(uid) != ADMIN_ID:
                    self._reply(403, {"ok": False, "error": "forbidden"})
                    return
                rid = str(data.get("id") or "")
                cancel = bool(data.get("cancel"))
                with LOCK:
                    req = next((r for r in REQUESTS if r.get("id") == rid), None)
                    if req:
                        target_uid = str(req.get("uid") or "")
                        if cancel:
                            tp = PLAYERS.get(target_uid)
                            if tp:
                                if req.get("type") == "stars":
                                    tp["stars"] = int(tp.get("stars", 0) or 0) + int(req.get("n", 0) or 0)
                                elif req.get("id_gift"):
                                    tp.setdefault("inv", []).append(req["id_gift"])
                            save_players(immediate=True)
                        else:
                            log_withdraw(target_uid, req.get("name"), int(req.get("n") or req.get("stars") or 0))
                        remove_request(rid)
                self._reply(200, {"ok": True})

            elif self.path.startswith("/api/pass/state"):
                with LOCK:
                    _pass_ensure(me)
                    xp = float(me.get("passXp", 0) or 0)
                    self._reply(
                        200,
                        {
                            "ok": True,
                            "week": me["passWeek"],
                            "xp": round(xp, 2),
                            "maxXp": _pass_req_xp(len(PASS_LEVELS)),
                            "curLvl": _pass_calc_lvl(xp),
                            "royal": _pass_is_royal(me),
                            "price": PASS_PRICE,
                            "claimFree": list(me["passClaimFree"]),
                            "claimRoyal": list(me["passClaimRoyal"]),
                            "levels": [dict(x, reqXp=_pass_req_xp(x["lvl"])) for x in PASS_LEVELS],
                            "stars": int(me.get("stars", 0) or 0),
                        },
                    )

            elif self.path.startswith("/api/pass/buy"):
                link = bot.create_invoice_link(
                    provider_token="",
                    title="Aurora Pass · Королевский доступ",
                    description="Золотые награды, подарки Telegram и +25% XP",
                    payload="pay_pass",
                    currency="XTR",
                    prices=[LabeledPrice(label="Royal Pass", amount=PASS_PRICE)],
                )
                self._reply(200, {"ok": True, "invoice": link})

            elif self.path.startswith("/api/pass/claim"):
                lvl = int(data.get("lvl") or 0)
                track = str(data.get("track") or "free")
                item = next((x for x in PASS_LEVELS if x["lvl"] == lvl), None)
                if not item or track not in ("free", "royal"):
                    self._reply(200, {"ok": False, "error": "bad"})
                    return
                with LOCK:
                    _pass_ensure(me)
                    if _pass_calc_lvl(me["passXp"]) < lvl:
                        self._reply(200, {"ok": False, "error": "locked"})
                        return
                    if track == "royal" and not _pass_is_royal(me):
                        self._reply(200, {"ok": False, "error": "noroyal"})
                        return
                    claimed = me["passClaimFree"] if track == "free" else me["passClaimRoyal"]
                    if lvl in claimed:
                        self._reply(200, {"ok": False, "error": "claimed"})
                        return
                    claimed.append(lvl)
                    rew = item[track]
                    if rew["type"] == "stars":
                        me["stars"] = int(me.get("stars", 0) or 0) + int(rew["val"])
                    else:
                        me.setdefault("inv", []).append(rew["gid"])
                    save_players(immediate=True)
                    self._reply(200, {"ok": True, "stars": int(me["stars"]), "inv": list(me["inv"])})

            else:
                self._reply(404, {"ok": False, "error": "not_found"})
        except Exception as e:
            print("POST error:", e)
            traceback.print_exc()
            self._reply(500, {"ok": False})

    def log_message(self, *args):
        pass


@bot.pre_checkout_query_handler(func=lambda q: True)
def pre_checkout(q):
    try:
        bot.answer_pre_checkout_query(q.id, ok=True)
    except Exception:
        pass


@bot.message_handler(content_types=["successful_payment"])
def on_payment(message):
    payload = message.successful_payment.invoice_payload
    amount = int(message.successful_payment.total_amount)
    user_dict = {
        "id": message.from_user.id,
        "username": message.from_user.username or "",
        "first_name": message.from_user.first_name or "Игрок",
    }
    me = ensure_player(user_dict)
    uid = str(message.from_user.id)
    if payload == "pay_pass":
        with LOCK:
            base = int(me.get("passUntil", 0) or 0)
            me["passUntil"] = max(base, int(time.time() * 1000)) + 30 * 86400000
            save_players(immediate=True)
        reward_ref_deposit(uid, amount, display_name(message.from_user))
        bot.send_message(message.chat.id, "👑 Royal Pass активирован на 30 дней!")
        return
    with LOCK:
        me["stars"] = int(me.get("stars", 0) or 0) + amount
        save_players(immediate=True)
    reward_ref_deposit(uid, amount, display_name(message.from_user))
    bot.send_message(message.chat.id, f"✅ Зачислено <b>+{amount} ⭐</b>!", parse_mode="HTML")


@bot.callback_query_handler(func=lambda c: c.data.startswith(("wd_ok_", "wd_no_", "gft_auto_", "gft_no_")))
def on_admin_cb(c):
    if not c.from_user or int(c.from_user.id) != ADMIN_ID:
        bot.answer_callback_query(c.id, "Нет доступа", show_alert=True)
        return
    parts = c.data.split("_")
    uid = parts[2]
    with LOCK:
        req = next((r for r in REQUESTS if str(r.get("uid")) == uid), None)
    if req:
        if c.data.startswith("wd_ok_"):
            log_withdraw(uid, req.get("name"), int(req.get("n", 0) or 0))
            remove_request(req["id"])
        elif c.data.startswith("wd_no_"):
            with LOCK:
                tp = PLAYERS.get(uid)
                if tp:
                    tp["stars"] = int(tp.get("stars", 0) or 0) + int(req.get("n", 0) or 0)
                save_players(immediate=True)
            remove_request(req["id"])
        elif c.data.startswith("gft_auto_"):
            gid = req.get("id_gift")
            if gid and not send_real_gift(uid, gid):
                with LOCK:
                    tp = PLAYERS.get(uid)
                    if tp:
                        tp.setdefault("inv", []).append(gid)
                    save_players(immediate=True)
            remove_request(req["id"])
        elif c.data.startswith("gft_no_"):
            gid = req.get("id_gift")
            if gid:
                with LOCK:
                    tp = PLAYERS.get(uid)
                    if tp:
                        tp.setdefault("inv", []).append(gid)
                    save_players(immediate=True)
            remove_request(req["id"])
    bot.answer_callback_query(c.id, "Готово")


@bot.message_handler(commands=["start"])
def cmd_start(message):
    ensure_season()
    parts = (message.text or "").split(maxsplit=1)
    ref_code = parts[1].strip() if len(parts) > 1 else ""
    ensure_player(
        {
            "id": message.from_user.id,
            "username": message.from_user.username or "",
            "first_name": message.from_user.first_name or "Игрок",
        },
        ref_code=ref_code,
    )
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("✨ Открыть приложение", web_app=telebot.types.WebAppInfo(url=PUBLIC_URL)))
    bot.send_message(
        message.chat.id,
        "🌌 Добро пожаловать в облачно-неоновый зал! Жми кнопку ниже, чтобы открыть игры, боксы и витрину подарков.",
        reply_markup=kb,
    )


def run_api():
    port = int(os.environ.get("PORT", "8080") or 8080)
    ThreadingHTTPServer(("0.0.0.0", port), ApiHandler).serve_forever()


if __name__ == "__main__":
    load_all()
    ensure_season()
    threading.Thread(target=_players_flush_loop, daemon=True).start()
    threading.Thread(target=crash_auto_loop, daemon=True).start()
    threading.Thread(target=arena_loop, daemon=True).start()
    threading.Thread(target=refresh_gift_market, args=(True,), daemon=True).start()
    threading.Thread(target=run_api, daemon=True).start()
    while True:
        try:
            bot.infinity_polling(timeout=25, long_polling_timeout=25, skip_pending=True)
        except Exception as e:
            print("polling error:", e)
            time.sleep(3)
