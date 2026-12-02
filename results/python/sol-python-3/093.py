from decimal import Decimal
from unicodedata import category

from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    filename = "/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"
    with open(path(filename), "rb") as source:
        catalog = BeautifulSoup(source, "html.parser")

    total = Decimal("0")
    for product in catalog.select("div.product"):
        price = product.select_one("span.price")
        if price is None:
            continue
        amount = "".join(
            char for char in price.get_text()
            if not char.isspace() and char != "," and category(char) != "Sc"
        )
        total += Decimal(amount)

    return {"sum": float(total)}
