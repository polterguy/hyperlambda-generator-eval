import os
import requests
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET

from runtime import HttpError, path


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/forms/"

    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch teams page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    root = ET.Element("teams")

    for row in soup.select("tr.team"):
        name_cell = row.select_one("td.name")
        wins_cell = row.select_one("td.wins")
        if name_cell is None or wins_cell is None:
            continue

        team = ET.SubElement(root, "team")
        ET.SubElement(team, "name").text = name_cell.get_text().strip()
        ET.SubElement(team, "wins").text = wins_cell.get_text().strip()

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.xml"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    ET.ElementTree(root).write(output_path, encoding="utf-8", xml_declaration=True)

    return {"count": len(root)}
