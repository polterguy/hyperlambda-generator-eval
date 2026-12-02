import csv

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


URL = "https://www.scrapethissite.com/pages/forms/"
OUTPUT = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.csv"
COLUMNS = ("name", "year", "wins", "losses")


def handle(args, request, response):
    try:
        with requests.get(URL, timeout=30) as page:
            page.raise_for_status()
            document = BeautifulSoup(page.content, "html.parser")
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the hockey standings page.") from exc

    records = []
    for row in document.select("table tr.team"):
        record = {}
        for column in COLUMNS:
            cell = row.select_one(f"td.{column}")
            if cell is None:
                raise HttpError(502, f"A team row is missing its {column} cell.")
            record[column] = cell.get_text().strip()
        records.append(record)

    with open(path(OUTPUT), "w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(records)

    return {"count": len(records)}
