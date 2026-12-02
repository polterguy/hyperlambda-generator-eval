import json

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/forms/"
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", url=url, error=str(exc))
        raise HttpError(502, f"Failed to fetch page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    teams = []
    for row in soup.select("tr.team"):
        name_td = row.select_one("td.name")
        wins_td = row.select_one("td.wins")
        if name_td is None or wins_td is None:
            continue
        name = name_td.get_text(strip=True)
        wins_text = wins_td.get_text(strip=True)
        try:
            wins = int(wins_text)
        except ValueError:
            continue
        if wins > 40:
            teams.append({"name": name, "wins": wins})

    out_file = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/winning-teams.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(teams, f)

    log("info", "Wrote winning teams", count=len(teams), file=out_file)
    return {"count": len(teams)}
