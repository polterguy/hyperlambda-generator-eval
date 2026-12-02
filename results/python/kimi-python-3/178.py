import csv

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://books.toscrape.com/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/book-prices.csv"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    records = []
    for article in soup.select("article.product_pod"):
        anchor = article.select_one("h3 a")
        price_el = article.select_one("p.price_color")
        if anchor is None or price_el is None:
            continue
        title = anchor.get("title", "")
        price = price_el.get_text(strip=True)
        if price.startswith("£"):
            price = price[1:]
        records.append({"title": title, "price": price})

    real_path = path(OUTPUT_FILE)
    with open(real_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["title", "price"])
        writer.writeheader()
        writer.writerows(records)

    log("info", "wrote book prices", file=OUTPUT_FILE, count=len(records))

    return {"count": len(records)}
