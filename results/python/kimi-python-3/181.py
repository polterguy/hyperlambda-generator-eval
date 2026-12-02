import csv
from collections import Counter

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://quotes.toscrape.com/"

    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", url=url, error=str(exc))
        raise HttpError(502, f"Failed to fetch {url}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    counts = Counter()
    for quote_div in soup.find_all("div", class_="quote"):
        author_tag = quote_div.find("small", class_="author")
        if author_tag is not None:
            counts[author_tag.get_text(strip=True)] += 1

    csv_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/author-counts.csv"
    )
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["author", "count"])
        for author in sorted(counts):
            writer.writerow([author, counts[author]])

    log("info", "Wrote author counts", path=csv_path, authors=len(counts))
    return {"count": len(counts)}
