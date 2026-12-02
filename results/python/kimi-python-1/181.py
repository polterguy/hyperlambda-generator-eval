import csv
import os
from collections import Counter

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


URL = "https://quotes.toscrape.com/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/author-counts.csv"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    counts = Counter()
    for quote_div in soup.find_all("div", class_="quote"):
        author_tag = quote_div.find("small", class_="author")
        if author_tag is not None:
            counts[author_tag.get_text(strip=True)] += 1

    real_path = path(OUTPUT_FILE)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)

    with open(real_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["author", "count"])
        for author, count in counts.items():
            writer.writerow([author, count])

    return {"count": len(counts)}
