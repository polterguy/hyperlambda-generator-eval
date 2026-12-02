import json
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Could not fetch the books page.") from None

    soup = BeautifulSoup(page.content, "html.parser")
    books = []
    for article in soup.select("article.product_pod"):
        anchor = article.select_one("h3 a[title]")
        price = article.select_one("p.price_color")
        if anchor is None or price is None:
            raise HttpError(502, "A book on the page is missing its title or price.")
        books.append({"title": anchor["title"], "price": price.get_text(strip=True)})

    output = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/books.json"))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(books, ensure_ascii=False), encoding="utf-8")
    return {"count": len(books)}
