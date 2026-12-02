import json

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
        raise HttpError(502, "Could not fetch the hockey teams page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    teams = []
    try:
        for row in soup.select("table tr.team"):
            name = row.select_one("td.name").get_text().strip()
            wins = int(row.select_one("td.wins").get_text().strip())
            losses = int(row.select_one("td.losses").get_text().strip())
            teams.append({"name": name, "wins": wins, "losses": losses})
    except (AttributeError, ValueError) as exc:
        raise HttpError(502, "The hockey teams page contains an invalid team row.") from exc

    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.json"),
        "w",
        encoding="utf-8",
    ) as output:
        json.dump(teams, output, ensure_ascii=False)

    return {"count": len(teams)}
