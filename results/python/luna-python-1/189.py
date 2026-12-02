from html import escape

from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.html")
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            soup = BeautifulSoup(file.read(), "html.parser")
    except OSError:
        raise HttpError(500, "Could not read the people file")

    items = []
    for row in soup.select("tr.person"):
        name_cell = row.select_one("td.name")
        city_cell = row.select_one("td.city")
        if name_cell is None or city_cell is None:
            continue
        name = name_cell.get_text()
        city = city_cell.get_text()
        items.append(f"<li>{escape(name)} - {escape(city)}</li>")

    return {"html": "<ul>" + "".join(items) + "</ul>"}
