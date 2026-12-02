from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), "rb") as catalog:
        document = BeautifulSoup(catalog, "html.parser")

    product = document.select_one("div.product")
    heading = product.find("h4") if product is not None else None
    if heading is None:
        raise HttpError(404, "First product name not found.")

    return {"first_product": heading.get_text(strip=True)}
