from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.html"), "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "html.parser")
    except OSError:
        raise HttpError(500, "Unable to read people.html")

    import html

    items = []
    for row in soup.select("tr.person"):
        name_cell = row.select_one("td.name")
        city_cell = row.select_one("td.city")
        name = name_cell.get_text(" ", strip=True) if name_cell else ""
        city = city_cell.get_text(" ", strip=True) if city_cell else ""
        items.append(f"<li>{html.escape(name)} - {html.escape(city)}</li>")

    return {"html": "<ul>" + "".join(items) + "</ul>"}
