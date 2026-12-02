import csv
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    url = "https://quotes.toscrape.com/"
    try:
        page = requests.get(url, timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch quotes page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    counts = {}
    for quote in soup.select("div.quote"):
        author = quote.select_one("small.author")
        if author:
            name = author.get_text(strip=True)
            counts[name] = counts.get(name, 0) + 1

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/author-counts.csv"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["author", "count"])
        writer.writeheader()
        for author, count in sorted(counts.items()):
            writer.writerow({"author": author, "count": count})

    return {"count": len(counts)}
