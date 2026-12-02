import re
from decimal import Decimal

from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            html = f.read()
    except FileNotFoundError:
        raise HttpError(404, "File not found: catalog.html")

    soup = BeautifulSoup(html, "lxml")

    total = Decimal("0")
    for product in soup.find_all("div", class_="product"):
        price_el = product.find("span", class_="price")
        if price_el is None:
            continue
        text = price_el.get_text(strip=True)
        cleaned = re.sub(r"[^\d.\-]", "", text)
        if cleaned in ("", "-", ".", "-."):
            continue
        try:
            total += Decimal(cleaned)
        except Exception:
            log("error", "Could not parse price", text=text)

    total = total.quantize(Decimal("0.01"))
    return {"sum": float(total)}
