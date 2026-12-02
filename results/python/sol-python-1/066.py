from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), "rb") as file:
        catalog = BeautifulSoup(file.read(), "html.parser")

    for product in catalog.select("div.product"):
        name = product.find("h4")
        if name is not None and name.get_text().strip() == "Ladder":
            price = product.select_one("span.price")
            if price is not None:
                return {"price": price.get_text()}
            raise HttpError(404, "Price not found for Ladder")

    raise HttpError(404, "Product not found: Ladder")
