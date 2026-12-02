import json

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/forms/"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the teams page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    teams = []
    for row in soup.select("tr.team"):
        name_cell = row.select_one("td.name")
        wins_cell = row.select_one("td.wins")
        if name_cell is None or wins_cell is None:
            raise HttpError(502, "A team row is missing its name or wins.")
        try:
            wins = int(wins_cell.get_text().strip())
        except ValueError as exc:
            raise HttpError(502, "A team row has an invalid wins value.") from exc
        if wins > 40:
            teams.append({"name": name_cell.get_text().strip(), "wins": wins})

    output = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/winning-teams.json")
    with open(output, "w", encoding="utf-8") as file:
        json.dump(teams, file, ensure_ascii=False)

    return {"count": len(teams)}
