import csv
import io
import os

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    url = "https://books.toscrape.com/"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch the books page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    records = []

    for article in soup.select("article.product_pod"):
        anchor = article.select_one("h3 a")
        price_element = article.select_one("p.price_color")
        if anchor is None or price_element is None:
            continue

        title = anchor.get("title")
        if not title:
            continue

        price = price_element.get_text(strip=True)
        if price.startswith("£"):
            price = price[1:]

        records.append({"title": title, "price": price})

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/book-prices.csv"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=["title", "price"])
        writer.writeheader()
        writer.writerows(records)

    return {"count": len(records)}
