import csv
from collections import Counter
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch quotes page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    counts = Counter()

    for quote in soup.select("div.quote"):
        author = quote.select_one("small.author")
        if author:
            counts[author.get_text(strip=True)] += 1

    output_path = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/author-counts.csv"))
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=["author", "count"])
        writer.writeheader()
        for author, count in sorted(counts.items()):
            writer.writerow({"author": author, "count": count})

    return {"count": len(counts)}
