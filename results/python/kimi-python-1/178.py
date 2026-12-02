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
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    records = []
    for article in soup.select("article.product_pod"):
        h3 = article.find("h3")
        anchor = h3.find("a") if h3 else None
        title = anchor.get("title", "") if anchor else ""

        price_el = article.find("p", class_="price_color")
        price = price_el.get_text(strip=True) if price_el else ""
        if price.startswith("£"):
            price = price[1:]

        records.append({"title": title, "price": price})

    real_path = path(OUTPUT_FILE)
    with open(real_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price"])
        writer.writeheader()
        writer.writerows(records)

    log("info", "Wrote book prices CSV", count=len(records), file=OUTPUT_FILE)

    return {"count": len(records)}
