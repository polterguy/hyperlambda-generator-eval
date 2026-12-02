import json
import os
from decimal import Decimal

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://books.toscrape.com/"
OUTPUT_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/expensive-books.json"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    books = []
    for article in soup.select("article.product_pod"):
        h3 = article.find("h3")
        anchor = h3.find("a") if h3 is not None else None
        if anchor is None or not anchor.has_attr("title"):
            continue
        title = anchor["title"]

        price_el = article.select_one("p.price_color")
        if price_el is None:
            continue
        price_text = price_el.get_text(strip=True)
        if price_text.startswith("£"):
            price_text = price_text[1:]
        try:
            price = Decimal(price_text)
        except Exception:
            continue

        if price > 50:
            books.append({"title": title, "price": float(price)})

    real_path = path(OUTPUT_PATH)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=2)

    log("info", "Wrote expensive books", count=len(books), output=OUTPUT_PATH)

    return {"count": len(books)}
