from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            html = f.read()
    except OSError:
        raise HttpError(404, "Catalog file not found")

    soup = BeautifulSoup(html, "lxml")

    for product in soup.find_all("div", class_="product"):
        name_el = product.find("h4")
        if name_el is None:
            continue
        if name_el.get_text(strip=True) == "Ladder":
            price_el = product.find("span", class_="price")
            if price_el is None:
                raise HttpError(404, "Price for product 'Ladder' not found")
            return {"price": price_el.get_text(strip=True)}

    raise HttpError(404, "Product 'Ladder' not found")
