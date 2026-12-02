import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    url = "https://books.toscrape.com/"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Unable to fetch books page: {exc}")

    soup = BeautifulSoup(page.text, "lxml")
    books = []

    for article in soup.select("article.product_pod"):
        title_element = article.select_one("h3 a[title]")
        price_element = article.select_one("p.price_color")
        if title_element is None or price_element is None:
            continue

        displayed_price = price_element.get_text(strip=True)
        try:
            price = Decimal(displayed_price.removeprefix("£"))
        except InvalidOperation:
            continue

        if price > 50:
            books.append({"title": title_element["title"], "price": float(price)})

    output_path = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/expensive-books.json"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(books, ensure_ascii=False), encoding="utf-8")

    return {"count": len(books)}
