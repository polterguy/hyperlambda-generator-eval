from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    for product in soup.select("div.product"):
        name = product.find("h4")
        if name and name.get_text(strip=True) == "Ladder":
            price = product.select_one("span.price")
            if price is None:
                raise HttpError(404, "Price not found for Ladder")
            return {"price": price.get_text(strip=True)}

    raise HttpError(404, "Product Ladder not found")
