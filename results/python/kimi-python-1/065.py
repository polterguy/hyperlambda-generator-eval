from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    try:
        with open(real_path, "r", encoding="utf-8") as f:
            html = f.read()
    except OSError as exc:
        raise HttpError(500, f"Could not read catalog.html: {exc}")

    soup = BeautifulSoup(html, "lxml")
    product = soup.find("div", class_="product")
    if product is None:
        raise HttpError(404, "No product found in catalog.html")

    h4 = product.find("h4")
    if h4 is None:
        raise HttpError(404, "First product has no h4 element")

    return {"first_product": h4.get_text(strip=True)}
