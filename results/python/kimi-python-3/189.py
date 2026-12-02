from runtime import path
from bs4 import BeautifulSoup


def handle(args, request, response):
    html_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/people.html")
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    soup = BeautifulSoup(content, "lxml")

    ul = soup.new_tag("ul")
    for row in soup.select("tr.person"):
        name_td = row.select_one("td.name")
        city_td = row.select_one("td.city")
        name = name_td.get_text(strip=True) if name_td else ""
        city = city_td.get_text(strip=True) if city_td else ""
        li = soup.new_tag("li")
        li.string = f"{name} - {city}"
        ul.append(li)

    return {"html": str(ul)}
