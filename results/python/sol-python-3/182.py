import csv
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path

URL = "https://www.scrapethissite.com/pages/forms/"
OUTPUT = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.csv"
COLUMNS = ("name", "year", "wins", "losses")


def handle(args, request, response):
    try:
        page = requests.get(URL, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the hockey statistics page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    records = []
    for row in soup.select("tr.team"):
        record = {}
        for column in COLUMNS:
            cell = row.select_one(f"td.{column}")
            if cell is None:
                raise HttpError(502, f"A team row is missing the {column} cell.")
            record[column] = cell.get_text().strip()
        records.append(record)

    destination = Path(path(OUTPUT))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(records)

    return {"count": len(records)}
