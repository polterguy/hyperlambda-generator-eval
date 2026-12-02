from decimal import Decimal
import re

from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(file_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    total = Decimal("0")
    for product in soup.select("div.product"):
        price = product.select_one("span.price")
        if price is None:
            continue
        text = price.get_text(strip=True).replace(",", "")
        match = re.search(r"[-+]?\d+(?:\.\d+)?", text)
        if match:
            total += Decimal(match.group())

    return {"sum": float(total)}
