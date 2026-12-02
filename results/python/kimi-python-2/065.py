from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"),
                  "r", encoding="utf-8") as f:
            html = f.read()
    except FileNotFoundError:
        raise HttpError(404, "catalog.html not found")

    soup = BeautifulSoup(html, "lxml")
    product = soup.find("div", class_="product")
    if product is None:
        raise HttpError(404, "No product found in catalog")

    name_el = product.find("h4")
    if name_el is None:
        raise HttpError(404, "First product has no name element")

    return {"first_product": name_el.get_text(strip=True)}
