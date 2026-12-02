import json
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get(
            "https://www.scrapethissite.com/pages/forms/", timeout=30
        )
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the team standings.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    teams = []
    for row in soup.select("tr.team"):
        name = row.select_one("td.name").get_text().strip()
        wins = int(row.select_one("td.wins").get_text().strip())
        if wins > 40:
            teams.append({"name": name, "wins": wins})

    output = Path(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/winning-teams.json")
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(teams, ensure_ascii=False), encoding="utf-8")

    return {"count": len(teams)}
