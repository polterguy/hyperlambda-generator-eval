from runtime import HttpError, path
from bs4 import BeautifulSoup


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(real_path, "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, "lxml")

    for div in soup.find_all("div", class_="product"):
        h4 = div.find("h4")
        if h4 is None:
            continue
        if h4.get_text(strip=True) == "Ladder":
            span = div.find("span", class_="price")
            if span is None:
                raise HttpError(404, "Price not found for product 'Ladder'")
            return {"price": span.get_text(strip=True)}

    raise HttpError(404, "Product 'Ladder' not found")
