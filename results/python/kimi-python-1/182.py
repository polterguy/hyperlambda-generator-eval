import csv
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path

URL = "https://www.scrapethissite.com/pages/forms/"
OUTPUT = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.csv"
COLUMNS = ["name", "year", "wins", "losses"]


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    records = []
    for row in soup.select("tr.team"):
        name = row.select_one("td.name")
        year = row.select_one("td.year")
        wins = row.select_one("td.wins")
        losses = row.select_one("td.losses")
        if not all((name, year, wins, losses)):
            continue
        records.append({
            "name": name.get_text(strip=True),
            "year": year.get_text(strip=True),
            "wins": wins.get_text(strip=True),
            "losses": losses.get_text(strip=True),
        })

    real_path = path(OUTPUT)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(records)

    return {"count": len(records)}
