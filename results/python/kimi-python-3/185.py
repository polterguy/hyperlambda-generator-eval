import json

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://www.scrapethissite.com/pages/forms/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/winning-teams.json"


def handle(args, request, response):
    try:
        page = requests.get(URL, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(page.text, "lxml")

    teams = []
    for row in soup.select("tr.team"):
        name_td = row.select_one("td.name")
        wins_td = row.select_one("td.wins")
        if name_td is None or wins_td is None:
            continue
        name = name_td.get_text(strip=True)
        try:
            wins = int(wins_td.get_text(strip=True))
        except ValueError:
            continue
        if wins > 40:
            teams.append({"name": name, "wins": wins})

    with open(path(OUTPUT_FILE), "w", encoding="utf-8") as f:
        json.dump(teams, f)

    log("info", "Wrote winning teams", count=len(teams), file=OUTPUT_FILE)

    return {"count": len(teams)}
