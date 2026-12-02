from runtime import HttpError, path, virtual, db_path, log
from bs4 import BeautifulSoup


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")

    try:
        with open(real_path, "r", encoding="utf-8") as f:
            html = f.read()
    except FileNotFoundError:
        raise HttpError(404, "File not found: catalog.html")
    except OSError as exc:
        raise HttpError(400, f"Could not read catalog.html: {exc}")

    soup = BeautifulSoup(html, "lxml")

    items = []
    for product in soup.find_all("div", class_="product"):
        h4 = product.find("h4")
        if h4 is not None:
            items.append(h4.get_text(strip=True))

    return {"items": items}
