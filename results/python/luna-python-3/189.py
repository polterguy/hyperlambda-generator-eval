from bs4 import BeautifulSoup
from html import escape
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.html")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "html.parser")
    except OSError:
        raise HttpError(500, "Unable to read people.html")

    items = []
    for row in soup.select("tr.person"):
        name_cell = row.select_one("td.name")
        city_cell = row.select_one("td.city")
        name = name_cell.get_text(strip=True) if name_cell else ""
        city = city_cell.get_text(strip=True) if city_cell else ""
        items.append(f"<li>{escape(name)} - {escape(city)}</li>")

    return {"html": "<ul>" + "".join(items) + "</ul>"}
