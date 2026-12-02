import os
import requests
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/forms/"

    try:
        page = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=30,
        )
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Unable to fetch the teams page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    root = ET.Element("teams")
    count = 0

    for row in soup.select("tr.team"):
        name_cell = row.select_one("td.name")
        wins_cell = row.select_one("td.wins")
        if name_cell is None or wins_cell is None:
            continue

        team = ET.SubElement(root, "team")
        ET.SubElement(team, "name").text = name_cell.get_text(strip=True)
        ET.SubElement(team, "wins").text = wins_cell.get_text(strip=True)
        count += 1

    xml_data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.xml"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "wb") as output_file:
        output_file.write(xml_data)

    return {"count": count}
