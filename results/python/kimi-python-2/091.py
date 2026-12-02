import re

from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            html = f.read()
    except FileNotFoundError:
        raise HttpError(404, "catalog.html not found")

    soup = BeautifulSoup(html, "lxml")

    expensive = 0
    for product in soup.find_all("div", class_="product"):
        price_span = product.find("span", class_="price")
        if price_span is None:
            continue
        text = price_span.get_text(strip=True)
        match = re.search(r"-?\d+(?:\.\d+)?", text.replace(",", ""))
        if not match:
            continue
        if float(match.group(0)) > 50:
            expensive += 1

    return {"expensive": expensive}
