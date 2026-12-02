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
        raise HttpError(502, "Could not fetch the book catalogue.") from exc

    soup = BeautifulSoup(page.content, "html.parser", from_encoding="utf-8")
    records = []
    for book in soup.select("article.product_pod"):
        title_link = book.select_one("h3 a[title]")
        price_element = book.select_one("p.price_color")
        if title_link is None or price_element is None:
            raise HttpError(502, "A book in the catalogue is missing its title or price.")
        records.append(
            (title_link["title"], price_element.get_text(strip=True).removeprefix("£"))
        )

    output = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/book-prices.csv"))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("title", "price"))
        writer.writerows(records)

    return {"count": len(records)}
