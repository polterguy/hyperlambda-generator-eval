import csv

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Unable to fetch the book listings.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    records = []
    for book in soup.select("article.product_pod"):
        anchor = book.select_one("h3 a[title]")
        price = book.select_one("p.price_color")
        if anchor is None or price is None:
            raise HttpError(502, "A book listing is missing its title or price.")
        records.append((anchor["title"], price.get_text(strip=True).removeprefix("£")))

    output = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/book-prices.csv")
    with open(output, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("title", "price"))
        writer.writerows(records)

    return {"count": len(records)}
