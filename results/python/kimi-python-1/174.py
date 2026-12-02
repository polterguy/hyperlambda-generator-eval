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
        raise HttpError(502, f"Failed to fetch {url}: {exc}")

    soup = BeautifulSoup(page.text, "lxml")

    books = []
    for article in soup.select("article.product_pod"):
        anchor = article.select_one("h3 a")
        price_el = article.select_one("p.price_color")
        books.append({
            "title": anchor.get("title", "") if anchor else "",
            "price": price_el.get_text(strip=True) if price_el else "",
        })

    out_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/books.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=2)

    log("info", "Scraped books and wrote JSON file", count=len(books), file=out_path)

    return {"count": len(books)}
