from decimal import Decimal
import re

from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(file_path, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, "html.parser")

    total = Decimal("0")
    for product in soup.find_all("div", class_="product"):
        price = product.find("span", class_="price")
        if price:
            text = price.get_text(strip=True).replace(",", "")
            match = re.search(r"[-+]?\d+(?:\.\d+)?", text)
            if match:
                total += Decimal(match.group())

    return {"sum": float(total)}
