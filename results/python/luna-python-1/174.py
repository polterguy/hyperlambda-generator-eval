import json
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    url = "https://books.toscrape.com/"
    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch books page: {exc}")

    soup = BeautifulSoup(result.text, "html.parser")
    books = []

    for article in soup.select("article.product_pod"):
        anchor = article.select_one("h3 a")
        price = article.select_one("p.price_color")
        if anchor is not None and price is not None:
            books.append({
                "title": anchor.get("title", ""),
                "price": price.get_text(strip=True),
            })

    output_path = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/books.json"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(books, ensure_ascii=False), encoding="utf-8")

    return {"count": len(books)}
