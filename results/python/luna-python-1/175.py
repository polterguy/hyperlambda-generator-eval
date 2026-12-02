import csv
import os

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://quotes.toscrape.com/"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch quotes page", error=str(exc))
        raise HttpError(502, "Failed to fetch quotes page")

    soup = BeautifulSoup(page.text, "html.parser")
    records = []
    for quote in soup.select("div.quote"):
        text = quote.select_one("span.text")
        author = quote.select_one("small.author")
        if text is not None and author is not None:
            records.append({
                "author": author.get_text(strip=True),
                "text": text.get_text(strip=True),
            })

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.csv"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["author", "text"])
        writer.writeheader()
        writer.writerows(records)

    return {"count": len(records)}
