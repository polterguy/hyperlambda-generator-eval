import re

from bs4 import BeautifulSoup

from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"),
              "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "lxml")

    expensive = 0
    for product in soup.find_all("div", class_="product"):
        price_span = product.find("span", class_="price")
        if price_span is None:
            continue
        text = price_span.get_text(strip=True)
        match = re.search(r"-?\d+(?:\.\d+)?", text.replace(",", ""))
        if match is None:
            continue
        if float(match.group(0)) > 50:
            expensive += 1

    return {"expensive": expensive}
