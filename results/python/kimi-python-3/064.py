from bs4 import BeautifulSoup

from runtime import path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    with open(real_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "lxml")

    ul = soup.find("ul", class_="tags")
    count = len(ul.find_all("li")) if ul is not None else 0

    return {"tags": count}
