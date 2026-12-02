from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(file_path, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, "html.parser")

    for product in soup.find_all("div", class_="product"):
        heading = product.find("h4")
        if heading is not None and heading.get_text(strip=True) == "Ladder":
            price = product.find("span", class_="price")
            if price is None:
                raise HttpError(404, "Price for Ladder not found")
            return {"price": price.get_text()}

    raise HttpError(404, "Product Ladder not found")
