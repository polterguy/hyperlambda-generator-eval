from runtime import HttpError, path, virtual, db_path, log
from bs4 import BeautifulSoup


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    try:
        with open(real_path, "r", encoding="utf-8") as f:
            html = f.read()
    except OSError:
        raise HttpError(404, "catalog.html could not be read")

    soup = BeautifulSoup(html, "lxml")

    product = soup.find("div", class_="product")
    if product is None:
        raise HttpError(404, "no product found in catalog")

    name_el = product.find("h4")
    if name_el is None:
        raise HttpError(404, "first product has no name element")

    return {"first_product": name_el.get_text(strip=True)}
