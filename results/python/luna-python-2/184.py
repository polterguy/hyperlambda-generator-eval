from pathlib import Path
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        result = requests.get(
            "https://www.scrapethissite.com/pages/forms/",
            timeout=30,
        )
        result.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch the teams page: {exc}")

    soup = BeautifulSoup(result.text, "html.parser")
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

    destination = Path(path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.xml"
    ))
    destination.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(destination, encoding="utf-8", xml_declaration=True)

    return {"count": count}
