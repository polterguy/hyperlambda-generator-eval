from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            html = f.read()
    except OSError as e:
        raise HttpError(404, f"Could not read catalog.html: {e}")

    soup = BeautifulSoup(html, "lxml")
    ul = soup.find("ul", class_="tags")
    count = len(ul.find_all("li")) if ul is not None else 0

    return {"tags": count}
