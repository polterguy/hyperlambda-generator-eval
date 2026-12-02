from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html"), encoding="utf-8") as file:
        soup = BeautifulSoup(file, "html.parser")

    tags_list = soup.select_one("ul.tags")
    return {"tags": len(tags_list.find_all("li")) if tags_list else 0}
