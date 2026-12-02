from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), "rb") as file:
        catalog = BeautifulSoup(file, "html.parser")

    product = catalog.select_one("div.product")
    heading = product.find("h4") if product is not None else None
    return {"first_product": heading.get_text().strip() if heading is not None else None}
