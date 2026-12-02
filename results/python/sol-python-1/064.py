from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), "rb") as file:
        soup = BeautifulSoup(file, "html.parser")
    return {"tags": len(soup.select("ul.tags li"))}
