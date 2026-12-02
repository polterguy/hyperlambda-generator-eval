import csv
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the book listing.") from exc

    soup = BeautifulSoup(page.content, "html.parser", from_encoding="utf-8")
    records = []
    for book in soup.select("article.product_pod"):
        anchor = book.select_one("h3 a[title]")
        price = book.select_one("p.price_color")
        if anchor is None or price is None:
            raise HttpError(502, "The book listing contains an incomplete record.")
        records.append((anchor["title"], price.get_text(strip=True).removeprefix("£")))

    destination = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/book-prices.csv"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(("title", "price"))
        writer.writerows(records)

    return {"count": len(records)}
