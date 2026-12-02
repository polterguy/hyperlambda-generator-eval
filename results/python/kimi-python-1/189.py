from runtime import HttpError, path, virtual, db_path, log
from bs4 import BeautifulSoup


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.html")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        raise HttpError(404, "The file people.html was not found")

    soup = BeautifulSoup(content, "html.parser")

    items = []
    for row in soup.find_all("tr", class_="person"):
        name_td = row.find("td", class_="name")
        city_td = row.find("td", class_="city")
        name = name_td.get_text(strip=True) if name_td else ""
        city = city_td.get_text(strip=True) if city_td else ""
        items.append(f"<li>{name} - {city}</li>")

    html = "<ul>" + "".join(items) + "</ul>"

    return {"html": html}
