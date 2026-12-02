import re
from pathlib import Path

from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        html = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")).read_text(
            encoding="utf-8"
        )
    except OSError:
        raise HttpError(404, "Catalog file not found")

    soup = BeautifulSoup(html, "html.parser")
    expensive = 0

    for product in soup.select("div.product"):
        price = product.select_one("span.price")
        if price is None:
            continue

        match = re.search(r"[-+]?(?:\d[\d,]*\.?\d*|\.\d+)", price.get_text())
        if match:
            try:
                if float(match.group().replace(",", "")) > 50:
                    expensive += 1
            except ValueError:
                pass

    return {"expensive": expensive}
