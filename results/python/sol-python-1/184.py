from pathlib import Path
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get(
            "https://www.scrapethissite.com/pages/forms/", timeout=30
        )
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the hockey teams page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    root = ET.Element("teams")
    for row in soup.select("table tr.team"):
        name = row.select_one("td.name")
        wins = row.select_one("td.wins")
        if name is None or wins is None:
            raise HttpError(502, "A team row is missing its name or wins.")
        team = ET.SubElement(root, "team")
        ET.SubElement(team, "name").text = name.get_text().strip()
        ET.SubElement(team, "wins").text = wins.get_text().strip()

    output = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.xml"))
    output.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(output, encoding="utf-8", xml_declaration=True)
    return {"count": len(root)}
