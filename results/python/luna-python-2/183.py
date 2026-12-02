import json
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/forms/"

    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch hockey teams", url=url, error=str(exc))
        raise HttpError(502, "Failed to fetch hockey teams page")

    soup = BeautifulSoup(page.text, "lxml")
    teams = []

    for row in soup.select("tr.team"):
        name_cell = row.select_one("td.name")
        wins_cell = row.select_one("td.wins")
        losses_cell = row.select_one("td.losses")
        if name_cell is None or wins_cell is None or losses_cell is None:
            continue

        try:
            teams.append({
                "name": name_cell.get_text(strip=True),
                "wins": int(wins_cell.get_text(strip=True)),
                "losses": int(losses_cell.get_text(strip=True)),
            })
        except ValueError as exc:
            raise HttpError(502, "Invalid team data on hockey teams page") from exc

    output_path = Path(path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.json"
    ))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(teams), encoding="utf-8")

    return {"count": len(teams)}
