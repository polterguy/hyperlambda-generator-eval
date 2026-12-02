from runtime import HttpError, path, virtual, db_path, log
from bs4 import BeautifulSoup


def handle(args, request, response):
    html_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    try:
        with open(html_path, "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "lxml")
    except FileNotFoundError:
        raise HttpError(404, "Catalog file not found")

    for product in soup.find_all("div", class_="product"):
        name_el = product.find("h4")
        if name_el and name_el.get_text(strip=True) == "Ladder":
            price_el = product.find("span", class_="price")
            if price_el is None:
                raise HttpError(404, "Price not found for product 'Ladder'")
            return {"price": price_el.get_text(strip=True)}

    raise HttpError(404, "Product 'Ladder' not found")
