import csv
from collections import Counter

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the quotes page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    counts = Counter()
    for quote in soup.select("div.quote"):
        author = quote.select_one("small.author")
        if author is not None:
            counts[author.get_text(strip=True)] += 1

    destination = "/modules/fine-tune-hyperlambda/generator-eval/workdir/author-counts.csv"
    with open(path(destination), "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("author", "count"))
        writer.writerows(counts.items())

    return {"count": len(counts)}
