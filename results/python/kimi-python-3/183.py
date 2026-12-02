import json
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://www.scrapethissite.com/pages/forms/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.json"


def handle(args, request, response):
    try:
        page = requests.get(
            URL,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; scraper/1.0)"},
        )
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(page.text, "lxml")

    teams = []
    for row in soup.select("tr.team"):
        name_cell = row.select_one("td.name")
        wins_cell = row.select_one("td.wins")
        losses_cell = row.select_one("td.losses")
        if name_cell is None or wins_cell is None or losses_cell is None:
            continue

        name = name_cell.get_text(strip=True)
        try:
            wins = int(wins_cell.get_text(strip=True))
            losses = int(losses_cell.get_text(strip=True))
        except ValueError:
            continue

        teams.append({"name": name, "wins": wins, "losses": losses})

    real_path = path(OUTPUT_FILE)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "w", encoding="utf-8") as fh:
        json.dump(teams, fh, ensure_ascii=False, indent=2)

    log("info", "Wrote hockey teams to JSON", count=len(teams), file=OUTPUT_FILE)

    return {"count": len(teams)}
