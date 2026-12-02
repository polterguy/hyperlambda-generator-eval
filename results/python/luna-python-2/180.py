import json
import os
from decimal import Decimal, InvalidOperation

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://books.toscrape.com/"

    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch books page", error=str(exc))
        raise HttpError(502, "Failed to fetch books page")

    soup = BeautifulSoup(page.text, "html.parser")
    books = []

    for article in soup.select("article.product_pod"):
        anchor = article.select_one("h3 a")
        price_element = article.select_one("p.price_color")
        if anchor is None or price_element is None:
            continue

        title = anchor.get("title")
        displayed_price = price_element.get_text(strip=True)
        if not title or not displayed_price.startswith("£"):
            continue

        try:
            price = Decimal(displayed_price[1:])
        except InvalidOperation:
            continue

        if price > 50:
            books.append({"title": title, "price": float(price)})

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/expensive-books.json"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(books, file, ensure_ascii=False)

    return {"count": len(books)}
