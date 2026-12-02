from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    ul = soup.find("ul", class_="tags")
    return {"tags": len(ul.find_all("li")) if ul else 0}
