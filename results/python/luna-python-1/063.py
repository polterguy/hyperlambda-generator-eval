from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(filename, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    items = []
    for product in soup.find_all("div", class_="product"):
        heading = product.find("h4")
        if heading is not None:
            items.append(heading.get_text(" ", strip=True))

    return {"items": items}
