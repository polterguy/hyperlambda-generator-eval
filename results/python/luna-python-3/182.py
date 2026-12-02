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
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch hockey data: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    records = []

    for row in soup.select("tr.team"):
        def cell_text(css_class):
            cell = row.select_one(f"td.{css_class}")
            return cell.get_text(strip=True) if cell else ""

        records.append({
            "name": cell_text("name"),
            "year": cell_text("year"),
            "wins": cell_text("wins"),
            "losses": cell_text("losses"),
        })

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.csv"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file, fieldnames=["name", "year", "wins", "losses"]
        )
        writer.writeheader()
        writer.writerows(records)

    return {"count": len(records)}
