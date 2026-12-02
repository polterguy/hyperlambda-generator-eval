import json
import os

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
        price = article.select_one("p.price_color")
        if anchor is not None and price is not None:
            books.append({
                "title": anchor.get("title", ""),
                "price": price.get_text(strip=True),
            })

    output_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/books.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as output:
        json.dump(books, output, ensure_ascii=False)

    return {"count": len(books)}
