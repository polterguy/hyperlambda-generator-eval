import csv
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://quotes.toscrape.com/"
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        raise HttpError(502, f"Failed to fetch page: {e}")

    soup = BeautifulSoup(resp.text, "lxml")

    records = []
    for div in soup.select("div.quote"):
        text_el = div.select_one("span.text")
        author_el = div.select_one("small.author")
        records.append({
            "author": author_el.get_text(strip=True) if author_el else "",
            "text": text_el.get_text(strip=True) if text_el else "",
        })

    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.csv")
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["author", "text"])
        writer.writeheader()
        writer.writerows(records)

    log("info", "quotes written", count=len(records), path=virtual(csv_path))

    return {"count": len(records)}
