from html import escape

from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.html"),
        "rb",
    ) as source:
        document = BeautifulSoup(source.read(), "html.parser")

    items = []
    for row in document.select("tr.person"):
        name = row.select_one("td.name").get_text().strip()
        city = row.select_one("td.city").get_text().strip()
        items.append(f"<li>{escape(name)} - {escape(city)}</li>")

    return {"html": "<ul>" + "".join(items) + "</ul>"}
