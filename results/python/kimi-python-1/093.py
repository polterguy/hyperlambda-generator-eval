import re
from decimal import Decimal

from bs4 import BeautifulSoup

from runtime import path

CATALOG = "/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"


def handle(args, request, response):
    with open(path(CATALOG), "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "lxml")

    total = Decimal("0")
    for product in soup.select("div.product"):
        price_span = product.select_one("span.price")
        if price_span is None:
            continue
        cleaned = re.sub(r"[^0-9.\-]", "", price_span.get_text())
        if cleaned:
            total += Decimal(cleaned)

    return {"sum": float(total)}
