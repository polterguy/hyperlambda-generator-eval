import csv
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://www.scrapethissite.com/pages/forms/"
OUTPUT_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.csv"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", error=str(exc))
        raise HttpError(502, f"Failed to fetch page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    records = []
    for row in soup.select("tr.team"):
        name_cell = row.select_one("td.name")
        year_cell = row.select_one("td.year")
        wins_cell = row.select_one("td.wins")
        losses_cell = row.select_one("td.losses")
        if not all([name_cell, year_cell, wins_cell, losses_cell]):
            continue
        records.append({
            "name": name_cell.get_text().strip(),
            "year": year_cell.get_text().strip(),
            "wins": wins_cell.get_text().strip(),
            "losses": losses_cell.get_text().strip(),
        })

    real_path = path(OUTPUT_PATH)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)

    with open(real_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "year", "wins", "losses"])
        writer.writeheader()
        writer.writerows(records)

    log("info", "Wrote hockey CSV", count=len(records), path=OUTPUT_PATH)

    return {"count": len(records)}
