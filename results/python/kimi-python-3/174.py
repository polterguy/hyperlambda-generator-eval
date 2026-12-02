import json

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://books.toscrape.com/"

    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        raise HttpError(502, f"Failed to fetch {url}: {e}")

    soup = BeautifulSoup(resp.text, "lxml")

    books = []
    for article in soup.select("article.product_pod"):
        anchor = article.select_one("h3 a")
        price_el = article.select_one("p.price_color")
        books.append({
            "title": anchor.get("title") if anchor else None,
            "price": price_el.get_text(strip=True) if price_el else None,
        })

    out_file = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/books.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(books, f, ensure_ascii=False, indent=2)

    log("info", "Books written", count=len(books), file=virtual(out_file))

    return {"count": len(books)}
