import re
from decimal import Decimal

from bs4 import BeautifulSoup

from runtime import path


def handle(args, request, response):
    html_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(html_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "lxml")

    total = Decimal("0")
    for product in soup.select("div.product"):
        price_el = product.select_one("span.price")
        if price_el is None:
            continue
        text = price_el.get_text(strip=True).replace(",", "")
        cleaned = re.sub(r"[^\d.\-]", "", text)
        if cleaned and cleaned not in ("-", ".", "-."):
            total += Decimal(cleaned)

    return {"sum": str(total)}
