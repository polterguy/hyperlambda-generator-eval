from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), "rb") as file:
        soup = BeautifulSoup(file, "html.parser")

    items = []
    for product in soup.select("div.product"):
        heading = product.find("h4")
        if heading is not None:
            items.append(heading.get_text().strip())

    return {"items": items}
