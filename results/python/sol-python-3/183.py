import json
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/forms/"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the hockey teams page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    teams = []
    for row in soup.select("tr.team"):
        name = row.select_one("td.name")
        wins = row.select_one("td.wins")
        losses = row.select_one("td.losses")
        if name is None or wins is None or losses is None:
            raise HttpError(502, "A hockey team row is missing a required field.")
        try:
            teams.append({
                "name": name.get_text().strip(),
                "wins": int(wins.get_text().strip()),
                "losses": int(losses.get_text().strip()),
            })
        except ValueError as exc:
            raise HttpError(502, "A hockey team row has invalid win or loss totals.") from exc

    output = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.json"))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(teams, ensure_ascii=False), encoding="utf-8")
    return {"count": len(teams)}
