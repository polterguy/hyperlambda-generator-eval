import json
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path

URL = "https://www.scrapethissite.com/pages/forms/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/winning-teams.json"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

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

    real_path = path(OUTPUT_FILE)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "w", encoding="utf-8") as f:
        json.dump(teams, f)

    return {"count": len(teams)}
