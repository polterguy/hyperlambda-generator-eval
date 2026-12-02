from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            soup = BeautifulSoup(file.read(), "html.parser")
    except FileNotFoundError:
        raise HttpError(404, "Catalog file not found")

    product = soup.select_one("div.product")
    if product is None:
        raise HttpError(404, "No products found in catalog")

    name = product.find("h4")
    if name is None:
        raise HttpError(404, "First product has no name")

    return {"first_product": name.get_text(" ", strip=True)}
