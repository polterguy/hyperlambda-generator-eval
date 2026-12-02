import json

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://www.scrapethissite.com/pages/forms/", timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the hockey teams page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    rows = soup.select("table tr.team")
    if not rows:
        raise HttpError(502, "No team rows found on the hockey teams page.")

    teams = []
    for row in rows:
        name = row.select_one("td.name")
        wins = row.select_one("td.wins")
        losses = row.select_one("td.losses")
        if name is None or wins is None or losses is None:
            raise HttpError(502, "A team row is missing required fields.")
        try:
            teams.append({
                "name": name.get_text().strip(),
                "wins": int(wins.get_text().strip()),
                "losses": int(losses.get_text().strip()),
            })
        except ValueError as exc:
            raise HttpError(502, "A team row contains an invalid win or loss count.") from exc

    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.json")
    with open(destination, "w", encoding="utf-8") as output:
        json.dump(teams, output, ensure_ascii=False)

    return {"count": len(teams)}
