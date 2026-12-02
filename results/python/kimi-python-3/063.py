from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")

    try:
        with open(real_path, "r", encoding="utf-8") as f:
            html = f.read()
    except OSError:
        raise HttpError(404, "Catalog file not found")

    soup = BeautifulSoup(html, "lxml")

    items = []
    for product in soup.find_all("div", class_="product"):
        h4 = product.find("h4")
        if h4 is not None:
            items.append(h4.get_text())

    return {"items": items}
