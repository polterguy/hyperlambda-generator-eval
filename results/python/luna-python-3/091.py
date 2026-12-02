from bs4 import BeautifulSoup
import re

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "html.parser")
    except OSError:
        raise HttpError(500, "Could not load catalog")

    expensive = 0
    for product in soup.find_all("div", class_="product"):
        price = product.find("span", class_="price")
        if price is None:
            continue
        match = re.search(r"[-+]?\d[\d,]*(?:\.\d+)?", price.get_text(" ", strip=True))
        if match:
            try:
                if float(match.group().replace(",", "")) > 50:
                    expensive += 1
            except ValueError:
                pass

    return {"expensive": expensive}
