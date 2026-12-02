from runtime import HttpError, path, virtual, db_path, log
from bs4 import BeautifulSoup


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.html")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
    except OSError:
        raise HttpError(404, "Could not read people.html")

    soup = BeautifulSoup(content, "html.parser")
    ul = soup.new_tag("ul")

    for row in soup.find_all("tr", class_="person"):
        name_td = row.find("td", class_="name")
        city_td = row.find("td", class_="city")
        name = name_td.get_text().strip() if name_td else ""
        city = city_td.get_text().strip() if city_td else ""
        li = soup.new_tag("li")
        li.string = f"{name} - {city}"
        ul.append(li)

    return {"html": str(ul)}
