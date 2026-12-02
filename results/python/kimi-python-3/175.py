import csv
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://quotes.toscrape.com/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.csv"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch quotes page", error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}")

    soup = BeautifulSoup(resp.text, "lxml")

    records = []
    for quote in soup.select("div.quote"):
        text_el = quote.select_one("span.text")
        author_el = quote.select_one("small.author")
        if text_el is None or author_el is None:
            continue
        records.append({
            "author": author_el.get_text(strip=True),
            "text": text_el.get_text(strip=True),
        })

    real_path = path(OUTPUT_FILE)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["author", "text"])
        writer.writeheader()
        writer.writerows(records)

    log("info", "wrote quotes CSV", file=OUTPUT_FILE, count=len(records))
    return {"count": len(records)}
