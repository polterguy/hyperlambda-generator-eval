import json
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/forms/"

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch the hockey teams page: {exc}")

    soup = BeautifulSoup(result.text, "html.parser")
    teams = []

    try:
        for row in soup.select("tr.team"):
            name_cell = row.select_one("td.name")
            wins_cell = row.select_one("td.wins")
            losses_cell = row.select_one("td.losses")
            if not name_cell or not wins_cell or not losses_cell:
                continue

            teams.append({
                "name": name_cell.get_text().strip(),
                "wins": int(wins_cell.get_text().strip()),
                "losses": int(losses_cell.get_text().strip()),
            })
    except (TypeError, ValueError) as exc:
        raise HttpError(502, f"Could not parse the hockey teams page: {exc}")

    virtual_path = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.json"
    file_path = path(virtual_path)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as output:
        json.dump(teams, output, ensure_ascii=False)

    return {"count": len(teams)}
