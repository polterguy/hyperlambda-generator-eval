import json
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


URL = "https://www.scrapethissite.com/pages/forms/"
OUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.json"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    teams = []
    for row in soup.select("tr.team"):
        name_td = row.select_one("td.name")
        wins_td = row.select_one("td.wins")
        losses_td = row.select_one("td.losses")
        if not (name_td and wins_td and losses_td):
            continue
        teams.append({
            "name": name_td.get_text(strip=True),
            "wins": int(wins_td.get_text(strip=True)),
            "losses": int(losses_td.get_text(strip=True)),
        })

    real_path = path(OUT_FILE)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "w", encoding="utf-8") as f:
        json.dump(teams, f, indent=2)

    log("info", "wrote hockey teams", count=len(teams), file=OUT_FILE)
    return {"count": len(teams)}
