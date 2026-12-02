import json
from decimal import Decimal
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the books page.") from exc

    soup = BeautifulSoup(page.content, "html.parser", from_encoding="utf-8")
    books = []
    for article in soup.select("article.product_pod"):
        title = article.select_one("h3 a")["title"]
        displayed_price = article.select_one("p.price_color").get_text(strip=True)
        price = Decimal(displayed_price.removeprefix("£"))
        if price > 50:
            books.append({"title": title, "price": float(price)})

    output = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/expensive-books.json"))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(books, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"count": len(books)}
