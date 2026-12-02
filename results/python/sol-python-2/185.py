import json

import requests
from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    page = requests.get(
        "https://www.scrapethissite.com/pages/forms/", timeout=30
    )
    page.raise_for_status()

    soup = BeautifulSoup(page.content, "html.parser")
    teams = []
    for row in soup.select("tr.team"):
        name = row.select_one("td.name").get_text().strip()
        wins = int(row.select_one("td.wins").get_text().strip())
        if wins > 40:
            teams.append({"name": name, "wins": wins})

    output = "/modules/fine-tune-hyperlambda/generator-eval/workdir/winning-teams.json"
    with open(path(output), "w", encoding="utf-8") as file:
        json.dump(teams, file, ensure_ascii=False)

    return {"count": len(teams)}
