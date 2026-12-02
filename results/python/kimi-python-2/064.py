from runtime import HttpError, path, virtual, db_path, log
from bs4 import BeautifulSoup


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/catalog.html")

    try:
        with open(real_path, "r", encoding="utf-8") as f:
            html = f.read()
    except FileNotFoundError:
        raise HttpError(404, "The file catalog.html was not found")
    except OSError as exc:
        raise HttpError(400, f"Could not read catalog.html: {exc}")

    soup = BeautifulSoup(html, "lxml")

    ul = soup.find("ul", class_="tags")
    if ul is None:
        raise HttpError(404, 'No "ul" element with the CSS class "tags" was found')

    return {"tags": len(ul.find_all("li"))}
