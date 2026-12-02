import json
import os

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, log


def handle(args, request, response):
    url = "https://books.toscrape.com/"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", error=str(exc))
        raise HttpError(502, f"Failed to fetch {url}")

    soup = BeautifulSoup(page.text, "lxml")

    books = []
    for article in soup.select("article.product_pod"):
        h3 = article.find("h3")
        anchor = h3.find("a") if h3 else None
        title = anchor.get("title") if anchor else None

        price_el = article.select_one("p.price_color")
        price_text = price_el.get_text(strip=True) if price_el else ""

        if not title or not price_text:
            continue

        price = float(price_text.lstrip("£"))
        if price > 50:
            books.append({"title": title, "price": price})

    out_file = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/expensive-books.json")
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as fh:
        json.dump(books, fh)

    log("info", "Wrote expensive books", count=len(books), file=out_file)
    return {"count": len(books)}
