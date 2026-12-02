import json
import os

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/forms/"

    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Unable to fetch the teams page: {exc}") from exc

    soup = BeautifulSoup(page.text, "html.parser")
    teams = []

    for row in soup.select("tr.team"):
        name_cell = row.select_one("td.name")
        wins_cell = row.select_one("td.wins")
        if name_cell is None or wins_cell is None:
            continue

        name = name_cell.get_text(strip=True)
        try:
            wins = int(wins_cell.get_text(strip=True))
        except ValueError:
            continue

        if wins > 40:
            teams.append({"name": name, "wins": wins})

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/winning-teams.json"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as output_file:
        json.dump(teams, output_file, ensure_ascii=False)

    return {"count": len(teams)}
