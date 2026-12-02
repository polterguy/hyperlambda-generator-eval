from decimal import Decimal
from unicodedata import category

from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), "rb") as catalog:
        soup = BeautifulSoup(catalog, "html.parser")

    total = Decimal("0")
    for product in soup.select("div.product"):
        text = product.select_one("span.price").get_text(strip=True)
        amount = "".join(
            char for char in text
            if char != "," and not char.isspace() and category(char) != "Sc"
        )
        total += Decimal(amount)

    return {"sum": float(total)}
