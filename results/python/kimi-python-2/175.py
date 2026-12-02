import csv
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://quotes.toscrape.com/"
OUTPUT = "/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.csv"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    records = []
    for quote_div in soup.select("div.quote"):
        text_span = quote_div.find("span", class_="text")
        author_small = quote_div.find("small", class_="author")
        if text_span is None or author_small is None:
            continue
        records.append(
            {
                "author": author_small.get_text(strip=True),
                "text": text_span.get_text(strip=True),
            }
        )

    real_path = path(OUTPUT)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["author", "text"])
        writer.writeheader()
        writer.writerows(records)

    log("info", "Wrote quotes CSV", count=len(records), file=OUTPUT)
    return {"count": len(records)}
