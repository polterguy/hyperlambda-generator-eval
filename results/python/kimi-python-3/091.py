import re

from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    try:
        with open(real_path, "r", encoding="utf-8") as f:
            html = f.read()
    except OSError as e:
        raise HttpError(500, f"Could not read catalog file: {e}")

    soup = BeautifulSoup(html, "lxml")

    count = 0
    for product in soup.find_all("div", class_="product"):
        price_span = product.find("span", class_="price")
        if price_span is None:
            continue
        text = price_span.get_text(strip=True)
        try:
            price = float(text)
        except ValueError:
            match = re.search(r"-?\d+(?:[.,]\d+)?", text)
            if not match:
                continue
            price = float(match.group(0).replace(",", "."))
        if price > 50:
            count += 1

    return {"expensive": count}
