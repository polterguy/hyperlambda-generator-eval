import re
from decimal import Decimal

from bs4 import BeautifulSoup

from runtime import path


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(filename, "rb") as source:
        catalog = BeautifulSoup(source.read(), "html.parser")

    total = Decimal("0")
    for product in catalog.select("div.product"):
        price = product.select_one("span.price").get_text(strip=True)
        amount = re.sub(r"[^\d.+-]", "", price)
        total += Decimal(amount)

    return {"sum": float(total)}
