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
        raise HttpError(502, f"Could not fetch the hockey teams page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    teams = []

    try:
        for row in soup.select("tr.team"):
            teams.append({
                "name": row.select_one("td.name").get_text(strip=True),
                "wins": int(row.select_one("td.wins").get_text(strip=True)),
                "losses": int(row.select_one("td.losses").get_text(strip=True)),
            })
    except (AttributeError, ValueError) as exc:
        raise HttpError(502, f"Could not parse the hockey teams page: {exc}")

    output_path = Path(path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.json"
    ))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(teams), encoding="utf-8")

    return {"count": len(teams)}
