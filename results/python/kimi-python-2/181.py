import csv

import requests
from bs4 import BeautifulSoup

from runtime import path


def handle(args, request, response):
    resp = requests.get("https://quotes.toscrape.com/", timeout=30)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "lxml")

    counts = {}
    for quote_div in soup.find_all("div", class_="quote"):
        author_tag = quote_div.find("small", class_="author")
        if author_tag is None:
            continue
        author = author_tag.get_text(strip=True)
        counts[author] = counts.get(author, 0) + 1

    csv_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/author-counts.csv"
    )
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["author", "count"])
        for author, count in counts.items():
            writer.writerow([author, count])

    return {"count": len(counts)}
