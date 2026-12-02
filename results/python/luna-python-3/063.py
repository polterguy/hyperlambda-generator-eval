from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    items = []
    for product in soup.find_all("div", class_="product"):
        heading = product.find("h4")
        if heading is not None:
            items.append(heading.get_text(" ", strip=True))

    return {"items": items}
