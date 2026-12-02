from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), "rb") as file:
        document = BeautifulSoup(file, "lxml")
    return {"tags": len(document.select("ul.tags li"))}
