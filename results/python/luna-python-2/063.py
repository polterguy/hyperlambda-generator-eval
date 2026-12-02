from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), encoding="utf-8") as file:
            soup = BeautifulSoup(file, "html.parser")
    except OSError:
        raise HttpError(500, "Could not load catalog")

    items = [
        heading.get_text(strip=True)
        for product in soup.select("div.product")
        if (heading := product.find("h4")) is not None
    ]
    return {"items": items}
