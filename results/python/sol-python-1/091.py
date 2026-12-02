from decimal import Decimal, InvalidOperation

from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    catalog = "/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"
    with open(path(catalog), "rb") as file:
        soup = BeautifulSoup(file.read(), "html.parser")

    expensive = 0
    for product in soup.select("div.product"):
        price = product.select_one("span.price")
        if price is None:
            continue
        try:
            amount = Decimal(price.get_text(strip=True))
        except InvalidOperation:
            continue
        if amount.is_finite() and amount > 50:
            expensive += 1

    return {"expensive": expensive}
