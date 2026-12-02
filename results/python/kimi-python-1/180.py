import json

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
        log("error", "Failed to fetch books page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    expensive = []
    for article in soup.select("article.product_pod"):
        h3 = article.find("h3")
        anchor = h3.find("a") if h3 is not None else None
        price_el = article.select_one("p.price_color")
        if anchor is None or price_el is None:
            continue

        title = anchor.get("title", "")
        price_text = price_el.get_text(strip=True)
        if price_text.startswith("£"):
            price_text = price_text[1:]
        try:
            price = float(price_text)
        except ValueError:
            continue

        if price > 50:
            expensive.append({"title": title, "price": price})

    with open(path(OUTPUT_PATH), "w", encoding="utf-8") as f:
        json.dump(expensive, f)

    log("info", "Wrote expensive books", count=len(expensive), file=OUTPUT_PATH)
    return {"count": len(expensive)}
