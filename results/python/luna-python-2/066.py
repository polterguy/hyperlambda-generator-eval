from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(file_path, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, "html.parser")

    for product in soup.find_all("div", class_="product"):
        name = product.find("h4")
        if name and name.get_text(strip=True) == "Ladder":
            price = product.find("span", class_="price")
            if price:
                return {"price": price.get_text().strip()}

    raise HttpError(404, "Product not found")
