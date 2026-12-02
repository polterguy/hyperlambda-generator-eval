from decimal import Decimal
from pathlib import Path

from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    catalog = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"))
    soup = BeautifulSoup(catalog.read_bytes(), "html.parser")
    expensive = 0

    for product in soup.select("div.product"):
        price = product.select_one("span.price")
        if price is not None and Decimal(price.get_text(strip=True)) > 50:
            expensive += 1

    return {"expensive": expensive}
