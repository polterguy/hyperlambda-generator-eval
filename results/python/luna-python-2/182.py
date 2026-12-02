import csv
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/forms/"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to fetch the hockey page")

    soup = BeautifulSoup(page.text, "html.parser")
    records = []

    for row in soup.select("tr.team"):
        records.append({
            "name": row.select_one("td.name").get_text(strip=True),
            "year": row.select_one("td.year").get_text(strip=True),
            "wins": row.select_one("td.wins").get_text(strip=True),
            "losses": row.select_one("td.losses").get_text(strip=True),
        })

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.csv"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    columns = ["name", "year", "wins", "losses"]
    with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(records)

    return {"count": len(records)}
