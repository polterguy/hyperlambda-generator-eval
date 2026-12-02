from html import escape
from pathlib import Path

from bs4 import BeautifulSoup
from runtime import path


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.html")
    soup = BeautifulSoup(Path(source).read_bytes(), "html.parser")

    items = []
    for row in soup.select("tr.person"):
        name = row.select_one("td.name").get_text().strip()
        city = row.select_one("td.city").get_text().strip()
        items.append(f"<li>{escape(name)} - {escape(city)}</li>")

    return {"html": "<ul>" + "".join(items) + "</ul>"}
