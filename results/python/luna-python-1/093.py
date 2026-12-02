from decimal import Decimal
import re

from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), encoding="utf-8") as file:
        soup = BeautifulSoup(file.read(), "html.parser")

    total = Decimal("0")
    pattern = re.compile(r"[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")

    for product in soup.find_all("div", class_="product"):
        price = product.find("span", class_="price")
        if price:
            match = pattern.search(price.get_text(" ", strip=True))
            if match:
                total += Decimal(match.group().replace(",", ""))

    return {"sum": float(total)}
