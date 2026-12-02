import json
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://books.toscrape.com/"

    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch books page", url=url, error=str(exc))
        raise HttpError(502, f"Failed to fetch {url}: {exc}")

    soup = BeautifulSoup(resp.text, "html.parser")

    books = []
    for article in soup.select("article.product_pod"):
        h3 = article.find("h3")
        anchor = h3.find("a") if h3 is not None else None
        title = anchor.get("title") if anchor is not None else None

        price_el = article.select_one("p.price_color")
        price = price_el.get_text(strip=True) if price_el is not None else None

        books.append({"title": title, "price": price})

    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/books.json")
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=2)

    log("info", "Wrote books JSON", file=file_path, count=len(books))

    return {"count": len(books)}
