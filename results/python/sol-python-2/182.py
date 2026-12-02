import csv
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
        raise HttpError(502, "Could not fetch the hockey standings page.") from exc

    columns = ("name", "year", "wins", "losses")
    soup = BeautifulSoup(page.content, "html.parser")
    records = []
    for row in soup.select("tr.team"):
        record = {}
        for column in columns:
            cell = row.select_one(f"td.{column}")
            if cell is None:
                raise HttpError(502, f"A team row is missing its {column} cell.")
            record[column] = cell.get_text().strip()
        records.append(record)

    destination = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.csv"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        writer.writerows(records)

    return {"count": len(records)}
