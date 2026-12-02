from bs4 import BeautifulSoup

from runtime import path


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(filename, "rb") as catalog:
        soup = BeautifulSoup(catalog, "html.parser")

    items = []
    for product in soup.select("div.product"):
        heading = product.find("h4")
        if heading is not None:
            items.append(heading.get_text().strip())

    return {"items": items}
