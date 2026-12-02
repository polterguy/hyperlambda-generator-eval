from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "html.parser")
    except FileNotFoundError:
        raise HttpError(404, "Catalog file not found")

    expensive = 0
    for product in soup.select("div.product"):
        price = product.select_one("span.price")
        if price is None:
            continue

        text = price.get_text(strip=True).replace(",", "")
        try:
            if float(text.lstrip("$€£")) > 50:
                expensive += 1
        except ValueError:
            continue

    return {"expensive": expensive}
