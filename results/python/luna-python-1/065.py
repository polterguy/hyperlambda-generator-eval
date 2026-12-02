from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(file_path, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, "html.parser")

    product = soup.find("div", class_="product")
    if product is None:
        raise HttpError(404, "No products found")

    heading = product.find("h4")
    if heading is None:
        raise HttpError(404, "Product name not found")

    return {"first_product": heading.get_text(strip=True)}
