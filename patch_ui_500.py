#!/usr/bin/env python3
import datetime
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(".")
INDEX_PATH = ROOT / "index.html"
BOT_PATH = ROOT / "bot.py"

PACK_CSS = r"""/* @PACK500:UI:CSS:START */
#cr-mult {
  display: none !important;
}
#cr-win {
  top: 6px !important;
  font-size: 14px !important;
}
.p5-btn-cases {
  background: linear-gradient(135deg, rgba(167, 125, 255, 0.92), rgba(88, 56, 196, 0.92)) !important;
  box-shadow: 0 6px 20px rgba(124, 92, 255, 0.34) !important;
}
.p5-btn-upg {
  background: linear-gradient(135deg, rgba(56, 242, 178, 0.9), rgba(16, 148, 118, 0.92)) !important;
  color: #061311 !important;
  box-shadow: 0 6px 20px rgba(56, 242, 178, 0.28) !important;
}
.p5-btn-pass {
  background: linear-gradient(135deg, rgba(255, 212, 102, 0.95), rgba(224, 134, 32, 0.95)) !important;
  color: #161004 !important;
  box-shadow: 0 6px 22px rgba(255, 196, 68, 0.32) !important;
}
.p5-modal {
  background: radial-gradient(ellipse at 50% 0%, rgba(44, 62, 122, 0.42), rgba(7, 10, 20, 0.96) 62%) !important;
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
}
.p5-card {
  width: 100%;
  max-width: 360px;
  padding: 14px;
  margin-bottom: 10px;
  border-radius: 18px;
  background: rgba(18, 26, 48, 0.72);
  border: 1px solid rgba(130, 170, 255, 0.18);
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.08);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.p5-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.p5-pill {
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 800;
  background: rgba(77, 226, 255, 0.14);
  border: 1px solid rgba(77, 226, 255, 0.3);
  color: #7eeeff;
}
.p5-bar {
  width: 100%;
  height: 8px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.09);
  overflow: hidden;
}
.p5-bar > i {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #4de2ff, #a77dff, #ffd466);
}
.p5-gift-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
  width: 100%;
  max-width: 360px;
}
.p5-gift {
  padding: 10px 8px;
  border-radius: 14px;
  background: rgba(16, 24, 44, 0.76);
  border: 1px solid rgba(255, 255, 255, 0.1);
  text-align: center;
  cursor: pointer;
}
.p5-gift.sel {
  border-color: #38f2b2;
  background: rgba(20, 62, 54, 0.56);
  box-shadow: 0 0 16px rgba(56, 242, 178, 0.25);
}
/* @PACK500:UI:CSS:END */"""

PACK_JS = r"""/* @PACK500:UI:JS:START */
(() => {
  "use strict";
  if (window.__pack500UI) return;
  window.__pack500UI = 1;

  const CRASH_K = 0.085;
  window.__crMultFromT = function (tMs) {
    const s = Math.max(0, Number(tMs) || 0) / 1000;
    const m = Math.exp(CRASH_K * s);
    if (m >= 25) return 25;
    return Math.max(1.01, Math.floor(m * 100) / 100);
  };

  function getInitData() {
    if (window.tg && window.tg.initData) return window.tg.initData;
    try {
      const hash = (location.hash || "").replace(/^#/, "");
      const q = new URLSearchParams(hash);
      const raw = q.get("tgWebAppData");
      if (raw) return raw;
    } catch (_) {}
    return "";
  }

  function ensureRocketLayer() {
    const wrap = document.getElementById("cr-cvwrap");
    if (!wrap) return;
    let layer = document.getElementById("m314-gift-layer");
    if (!layer) {
      layer = document.createElement("div");
      layer.id = "m314-gift-layer";
      wrap.appendChild(layer);
    }
    if (!layer.querySelector("svg")) {
      layer.innerHTML =
        '<svg viewBox="0 0 160 160" xmlns="http://w3.org">' +
        '<defs>' +
        '<linearGradient id="p5Body" x1="0" y1="0" x2="1" y2="1">' +
        '<stop offset="0%" stop-color="#f8fbff"/>' +
        '<stop offset="55%" stop-color="#60a5fa"/>' +
        '<stop offset="100%" stop-color="#1d4ed8"/>' +
        '</linearGradient>' +
        '<linearGradient id="p5Flame" x1="0" y1="0" x2="0" y2="1">' +
        '<stop offset="0%" stop-color="#fef08a"/>' +
        '<stop offset="55%" stop-color="#fb923c"/>' +
        '<stop offset="100%" stop-color="rgba(239,68,68,0)"/>' +
        '</linearGradient>' +
        '</defs>' +
        '<g transform="rotate(36 80 80)">' +
        '<ellipse cx="80" cy="128" rx="11" ry="24" fill="url(#p5Flame)"/>' +
        '<path d="M56 96 L38 116 L58 112 Z" fill="#f43f5e"/>' +
        '<path d="M104 96 L122 116 L102 112 Z" fill="#f43f5e"/>' +
        '<path d="M80 22 C102 44 106 76 100 108 L60 108 C54 76 58 44 80 22 Z" fill="url(#p5Body)" stroke="#e0f2fe" stroke-width="2.5"/>' +
        '<path d="M80 22 C91 33 96 44 98 52 L62 52 C64 44 69 33 80 22 Z" fill="#ef4444"/>' +
        '<circle cx="80" cy="74" r="14" fill="#0f172a" stroke="#e0f2fe" stroke-width="3"/>' +
        '<text x="80" y="79" text-anchor="middle" font-size="16">🐻</text>' +
        '</g></svg>';
    }
  }

  ensureRocketLayer();
  setInterval(ensureRocketLayer, 800);

  const origApiGet = window.apiGet;
  window.apiGet = async function (ep) {
    const path = String(ep || "");
    if (path.startsWith("/api/requests")) {
      const idata = getInitData();
      const sep = path.includes("?") ? "&" : "?";
      const url = API + path + (idata ? sep + "initData=" + encodeURIComponent(idata) : "");
      try {
        const res = await fetch(url, {
          method: "GET",
          headers: idata ? { "X-Init-Data": idata } : {}
        });
        if (!res.ok) return null;
        return await res.json();
      } catch (_) {
        return null;
      }
    }
    if (typeof origApiGet === "function") return origApiGet.call(this, ep);
    return null;
  };

  function setBal(stars) {
    if (stars == null) return;
    try {
      state.stars = Number(stars);
      saveState();
      updateHUD();
    } catch (_) {}
  }

  function makeModal(id, title, sub) {
    let el = document.getElementById(id);
    if (!el) {
      el = document.createElement("div");
      el.id = id;
      el.className = "modal p5-modal";
      el.innerHTML =
        '<button class="close-modal" onclick="closeModal(\'' + id + '\')">✕</button>' +
        '<div class="modal-header">' + title + '</div>' +
        '<div class="modal-sub">' + sub + '</div>' +
        '<div id="' + id + '-body" style="width:100%;display:flex;flex-direction:column;align-items:center"></div>';
      document.body.appendChild(el);
    }
    el.style.display = "flex";
    return document.getElementById(id + "-body");
  }

  window.openCases500 = function () {
    sfx("click");
    const body = makeModal("p5-cases", "📦 Кейсы", "Открывай кейсы и забирай звёзды прямо на баланс.");
    const tiers = [
      { id: "basic", name: "Снежный кейс", price: 25, top: "до 1 000 ⭐", icon: "❄️" },
      { id: "rare", name: "Неоновый кейс", price: 100, top: "до 2 500 ⭐", icon: "💎" },
      { id: "legend", name: "Легендарный кейс", price: 500, top: "до 15 000 ⭐", icon: "👑" }
    ];
    body.innerHTML =
      '<div id="p5-case-res" class="p5-card" style="text-align:center;display:none"></div>' +
      tiers.map((t) =>
        '<div class="p5-card">' +
          '<div class="p5-row"><b>' + t.icon + " " + t.name + '</b><span class="p5-pill">' + t.top + '</span></div>' +
          '<button class="btn p5-btn-cases" style="width:100%;max-width:none" onclick="rollCase500(\'' + t.id + '\')">Открыть за ' + t.price + ' ⭐</button>' +
        '</div>'
      ).join("");
  };

  window.rollCase500 = async function (tier) {
    sfx("click");
    const resBox = document.getElementById("p5-case-res");
    const r = await apiPost("/api/case/open", { initData: getInitData(), tier });
    if (!r || !r.ok) {
      toast(r && r.error === "stars" ? "Не хватает звёзд" : "Сервер недоступен", true);
      return;
    }
    setBal(r.stars);
    if (resBox) {
      resBox.style.display = "flex";
      resBox.innerHTML = r.win > 0
        ? '<b style="color:#38f2b2;font-size:18px">🎉 Выпало +' + r.win + ' ⭐</b>'
        : '<b style="color:#ff8a8a;font-size:15px">Пусто — повезёт в следующем кейсе</b>';
    }
    if (r.win > 0) {
      sfx("win");
      haptic("success");
    }
  };

  const UPG_LIST = [
    { id: "5170233102089322756", name: "Мишка", emoji: "🧸", price: 18 },
    { id: "5170145012310081615", name: "Сердечко", emoji: "💝", price: 18 },
    { id: "5168103777563050263", name: "Роза", emoji: "🌹", price: 30 },
    { id: "5170250947678437525", name: "Подарок", emoji: "🎁", price: 30 },
    { id: "5170144170496491616", name: "Торт", emoji: "🎂", price: 60 },
    { id: "5170564780938756245", name: "Ракета", emoji: "🚀", price: 60 },
    { id: "5170690322832818290", name: "Кольцо", emoji: "💍", price: 120 },
    { id: "5170521118301225164", name: "Бриллиант", emoji: "💎", price: 120 }
  ];
  let selGiftId = UPG_LIST[0].id;

  window.openUpgrade500 = function () {
    sfx("click");
    const body = makeModal("p5-upg", "⬆️ Апгрейд подарков", "Ставка от 1 до 100 ⭐ на шанс забрать подарок Telegram.");
    const render = () => {
      const stake = Math.max(1, Math.min(100, parseInt((document.getElementById("p5-upg-in") || {}).value, 10) || 10));
      const g = UPG_LIST.find((x) => x.id === selGiftId) || UPG_LIST[0];
      const chance = Math.min(95, Math.max(1, (stake / g.price) * 92));
      body.innerHTML =
        '<div class="p5-card">' +
          '<div class="p5-row"><span>Ставка (1–100 ⭐)</span><span class="p5-pill">Шанс ' + chance.toFixed(1) + '%</span></div>' +
          '<input id="p5-upg-in" type="number" min="1" max="100" value="' + stake + '" style="width:100%;padding:10px;border-radius:12px;border:1px solid #3a4a70;background:#10172b;color:#fff;font-size:18px;font-weight:900;text-align:center;pointer-events:auto">' +
          '<button class="btn p5-btn-upg" style="width:100%;max-width:none" onclick="rollUpgrade500()">Улучшить на ' + g.emoji + " " + g.name + '</button>' +
          '<div id="p5-upg-res" style="text-align:center;font-weight:800;font-size:14px"></div>' +
        '</div>' +
        '<div class="p5-gift-grid">' +
          UPG_LIST.map((it) =>
            '<div class="p5-gift' + (it.id === selGiftId ? " sel" : "") + '" onclick="pickUpgGift500(\'' + it.id + '\')">' +
              '<div style="font-size:28px">' + it.emoji + '</div>' +
              '<div style="font-weight:800;font-size:13px;margin-top:4px">' + it.name + '</div>' +
              '<div style="color:#ffd466;font-size:12px;font-weight:700">⭐ ' + it.price + '</div>' +
            '</div>'
          ).join("") +
        '</div>';
      const inp = document.getElementById("p5-upg-in");
      if (inp) inp.addEventListener("change", render);
    };
    window.pickUpgGift500 = function (gid) {
      selGiftId = gid;
      sfx("click");
      render();
    };
    render();
  };

  window.rollUpgrade500 = async function () {
    const stake = Math.max(1, Math.min(100, parseInt((document.getElementById("p5-upg-in") || {}).value, 10) || 10));
    const r = await apiPost("/api/upgrade/roll", { initData: getInitData(), stake, gift_id: selGiftId });
    const out = document.getElementById("p5-upg-res");
    if (!r || !r.ok) {
      toast(r && r.error === "stars" ? "Не хватает звёзд" : "Сервер недоступен", true);
      return;
    }
    setBal(r.stars);
    if (out) {
      out.style.color = r.win ? "#38f2b2" : "#ff8a8a";
      out.textContent = r.win
        ? "🎉 Успех! Выигран подарок " + r.gift.name + " (шанс " + r.chance + "%)"
        : "Не дотянул (шанс " + r.chance + "%) — попробуй ещё раз";
    }
    if (r.win) {
      sfx("win");
      haptic("success");
    }
  };

  window.openPass500 = async function () {
    sfx("click");
    const body = makeModal("p5-pass", "👑 Mishka Pass", "Набирай опыт в играх и забирай награды сезона.");
    body.innerHTML = '<div class="p5-card" style="text-align:center">Загружаю прогресс…</div>';
    const r = await apiPost("/api/pass/state", { initData: getInitData() });
    if (!r || !r.ok) {
      body.innerHTML = '<div class="p5-card" style="text-align:center;color:#ff8a8a">Не удалось загрузить Mishka Pass</div>';
      return;
    }
    const levels = r.levels || [];
    const pct = Math.min(100, Math.round((Number(r.xp || 0) / Math.max(1, Number(r.maxXp || 1))) * 100));
    body.innerHTML =
      '<div class="p5-card">' +
        '<div class="p5-row"><b>Уровень ' + r.curLvl + " / " + levels.length + '</b><span class="p5-pill">' + r.xp + ' XP</span></div>' +
        '<div class="p5-bar"><i style="width:' + pct + '%"></i></div>' +
        '<div class="p5-row">' +
          '<button class="btn p5-btn-upg" style="flex:1;max-width:none;font-size:13px" onclick="claimAllPass500()">Забрать всё</button>' +
          (r.royal
            ? '<span class="p5-pill">Royal активен</span>'
            : '<button class="btn p5-btn-pass" style="flex:1;max-width:none;font-size:13px" onclick="buyPass500()">Royal ' + r.price + ' ⭐</button>') +
        '</div>' +
      '</div>' +
      levels.map((lv) => {
        const fDone = (r.claimFree || []).includes(lv.lvl);
        const rDone = (r.claimRoyal || []).includes(lv.lvl);
        const open = r.curLvl >= lv.lvl;
        return (
          '<div class="p5-card">' +
            '<div class="p5-row">' +
              '<b>Ур. ' + lv.lvl + '</b>' +
              '<span style="font-size:12px;color:#93c5fd">Free: ' + lv.free.label + (fDone ? " ✓" : "") + '</span>' +
              '<span style="font-size:12px;color:#ffd466">Royal: ' + lv.royal.label + (rDone ? " ✓" : "") + '</span>' +
            '</div>' +
            (open && (!fDone || (r.royal && !rDone))
              ? '<button class="btn p5-btn-pass" style="width:100%;max-width:none;padding:8px;font-size:13px" onclick="claimPassLvl500(' + lv.lvl + ')">Забрать награду</button>'
              : "") +
          '</div>'
        );
      }).join("");
  };

  window.claimAllPass500 = async function () {
    const r = await apiPost("/api/pass/claim_all", { initData: getInitData() });
    if (r && r.ok) {
      setBal(r.stars);
      toast("👑 Забрано наград: " + r.count);
      openPass500();
    } else {
      toast("Пока нет доступных наград", true);
    }
  };

  window.claimPassLvl500 = async function (lvl) {
    await apiPost("/api/pass/claim", { initData: getInitData(), lvl, track: "free" });
    await apiPost("/api/pass/claim", { initData: getInitData(), lvl, track: "royal" });
    openPass500();
  };

  window.buyPass500 = async function () {
    const r = await apiPost("/api/pass/buy", { initData: getInitData() });
    if (r && r.ok && r.invoice) {
      try { tg.openInvoice(r.invoice); } catch (_) {}
    } else {
      toast("Оплата временно недоступна", true);
    }
  };

  function mountMenuButtons() {
    const menu = document.getElementById("menu");
    if (!menu || document.getElementById("p5-menu-row")) return;
    const row = document.createElement("div");
    row.id = "p5-menu-row";
    row.className = "btn-row";
    row.innerHTML =
      '<button class="btn p5-btn-cases" onclick="openCases500()">📦 Кейсы</button>' +
      '<button class="btn p5-btn-upg" onclick="openUpgrade500()">⬆️ Апгрейд</button>';
    const passBtn = document.createElement("button");
    passBtn.id = "p5-pass-btn";
    passBtn.className = "btn p5-btn-pass";
    passBtn.textContent = "👑 Mishka Pass";
    passBtn.onclick = openPass500;
    const arenaBtn = menu.querySelector(".btn-arena");
    if (arenaBtn && arenaBtn.parentNode === menu) {
      arenaBtn.insertAdjacentElement("afterend", row);
      row.insertAdjacentElement("afterend", passBtn);
    } else {
      menu.appendChild(row);
      menu.appendChild(passBtn);
    }
  }

  mountMenuButtons();
  setInterval(mountMenuButtons, 1000);
})();
/* @PACK500:UI:JS:END */"""


def patch_bot(text: str) -> list[str]:
    changes: list[str] = []
    old = 'u_adm = validate_init_data(self.headers.get("X-Init-Data", ""))'
    new = (
        'q_init = dict(parse_qsl(self.path.split("?", 1)[1])).get("initData", "") if "?" in self.path else ""\n'
        '                u_adm = validate_init_data(self.headers.get("X-Init-Data", "") or q_init)'
    )
    if old in text and "q_init =" not in text:
        text = text.replace(old, new, 1)
        BOT_PATH.write_text(text, encoding="utf-8")
        changes.append("добавлен резервный приём initData в query для GET /api/requests")
    return changes


def patch_index(html: str) -> list[str]:
    changes: list[str] = []
    html = re.sub(
        r"\n*/\* @PACK500:UI:CSS:START \*/.*?/\* @PACK500:UI:CSS:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )
    html = re.sub(
        r"\n*/\* @PACK500:UI:JS:START \*/.*?/\* @PACK500:UI:JS:END \*/\n*",
        "\n",
        html,
        flags=re.DOTALL,
    )
    if "/* @APPLY500:CSS:END */" in html:
        html = html.replace(
            "/* @APPLY500:CSS:END */",
            f"/* @APPLY500:CSS:END */\n{PACK_CSS}",
            1,
        )
        changes.append("добавлены неоновые стили и скрыт дубль #cr-mult")
    if "/* @A500:BRIDGE:END */" in html:
        html = html.replace(
            "/* @A500:BRIDGE:END */",
            f"/* @A500:BRIDGE:END */\n{PACK_JS}",
            1,
        )
        changes.append("восстановлены __crMultFromT, SVG-ракета Краша, /api/requests и экраны Кейсы/Апгрейд/Pass")
    INDEX_PATH.write_text(html, encoding="utf-8")
    return changes


def verify() -> int:
    subprocess.run([sys.executable, "-m", "py_compile", str(BOT_PATH)], check=True)
    html = INDEX_PATH.read_text(encoding="utf-8")
    tags = re.findall(r"<script(\s[^>]*)?>(.*?)</script>", html, re.DOTALL | re.IGNORECASE)
    ok = 0
    for attrs, body in tags:
        a = attrs or ""
        if re.search(r"\bsrc\s*=", a, re.IGNORECASE) or not body.strip():
            continue
        if re.search(r'type\s*=\s*["\']application/(?:ld\+)?json["\']', a, re.IGNORECASE):
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tmp:
            tmp.write(body)
            p = Path(tmp.name)
        try:
            subprocess.run(["node", "--check", str(p)], check=True)
            ok += 1
        finally:
            p.unlink(missing_ok=True)
    return ok


def main() -> None:
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = ROOT / "backups" / f"ui_{stamp}"
    bak.mkdir(parents=True, exist_ok=True)
    shutil.copy2(BOT_PATH, bak / "bot.py")
    shutil.copy2(INDEX_PATH, bak / "index.html")
    try:
        bc = patch_bot(BOT_PATH.read_text(encoding="utf-8"))
        ic = patch_index(INDEX_PATH.read_text(encoding="utf-8"))
        n_js = verify()
        print("bot.py:", bc or ["уже актуально"])
        print("index.html:", ic or ["уже актуально"])
        print(f"Проверено <script>: {n_js} | Бэкап: {bak}")
    except Exception as exc:
        shutil.copy2(bak / "bot.py", BOT_PATH)
        shutil.copy2(bak / "index.html", INDEX_PATH)
        print(f"ОШИБКА, откат: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
