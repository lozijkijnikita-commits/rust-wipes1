#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Получает ТОЧНЫЕ данные о серверах Rust с BattleMetrics API
и сохраняет их для веб-сайта (index.html).

Это Python-аналог твоего C# BattleMetricsClient:
  GET https://api.battlemetrics.com/servers?filter[game]=rust&...
В ответе для каждого сервера есть attributes.details.rust_wipes —
точные даты и типы вайпов (full / map / bp) + онлайн.

Результат пишется в:
  - data.js      (window.SERVER_DATA = {...})  -> для открытия index.html как файла
  - servers.json (то же самое)                 -> для запуска через локальный сервер

Запуск:
  python update_data.py            # один раз обновить и выйти
  python update_data.py --watch    # цикл: обновлять каждые 60с (Ctrl+C для выхода)

Токен опционален (бесплатный лимит ~60 запросов/мин).
Можно задать переменную окружения BM_API_TOKEN.
"""
import json
import sys
import time
import urllib.request
import urllib.error
import os
from datetime import datetime, timezone

API = "https://api.battlemetrics.com"
TOP = 50
REFRESH = 60
TOKEN = os.environ.get("BM_API_TOKEN", "").strip()


def fetch_servers():
    url = (f"{API}/servers?filter[game]=rust&filter[status]=online"
           f"&sort=-players&page[size]={TOP}")
    req = urllib.request.Request(url, headers={
        "User-Agent": "RustWipeTracker/1.0",
        "Accept": "application/json",
    })
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    return data.get("data", [])


def _parse_iso(ts):
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except Exception:
        return None


def normalize(raw):
    servers = []
    now = datetime.now(timezone.utc)
    for s in raw:
        a = s.get("attributes", {}) or {}
        details = a.get("details", {}) or {}
        wipes = details.get("rust_wipes") or []

        future = []
        for w in wipes:
            dt = _parse_iso(w.get("timestamp"))
            if dt and dt > now:
                future.append({"type": (w.get("type") or "?").lower(),
                               "time": dt.isoformat()})
        future.sort(key=lambda x: x["time"])

        next_wipe = future[0] if future else None

        servers.append({
            "id": s.get("id"),
            "name": a.get("name"),
            "players": a.get("players", 0),
            "maxPlayers": a.get("maxPlayers", 0),
            "region": (a.get("region") or "").upper() or "—",
            "status": a.get("status"),
            "nextWipe": next_wipe,
            "lastWipe": details.get("rust_last_wipe"),
            "allWipes": future[:5],
        })
    # сортируем: у кого ближайший вайп известен — вперёд, по времени
    def keyf(x):
        if x["nextWipe"]:
            return (0, x["nextWipe"]["time"])
        return (1, "")
    servers.sort(key=keyf)
    return servers


def write_output(servers):
    out = {
        "updated": datetime.now(timezone.utc).isoformat(),
        "count": len(servers),
        "servers": servers,
    }
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "data.js"), "w", encoding="utf-8") as f:
        f.write("window.SERVER_DATA = ")
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write(";\n")
    with open(os.path.join(here, "servers.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"[{datetime.now():%H:%M:%S}] серверов: {len(servers)} "
          f"-> data.js / servers.json")


def main():
    if "--watch" in sys.argv or "-w" in sys.argv:
        print(f"Режим обновления каждые {REFRESH}с. Ctrl+C для выхода.")
        try:
            while True:
                try:
                    write_output(normalize(fetch_servers()))
                except Exception as e:
                    print(f"Ошибка запроса: {e}")
                time.sleep(REFRESH)
        except KeyboardInterrupt:
            print("\nОстановлено.")
    else:
        write_output(normalize(fetch_servers()))


if __name__ == "__main__":
    main()
