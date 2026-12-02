from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    catalog = "/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"
    with open(path(catalog), "rb") as file:
        page = BeautifulSoup(file, "html.parser")

    for product in page.select("div.product"):
        name = product.find("h4")
        if name is not None and name.get_text().strip() == "Ladder":
            price = product.select_one("span.price")
            if price is not None:
                return {"price": price.get_text()}

    raise HttpError(404, "Price for Ladder not found")
