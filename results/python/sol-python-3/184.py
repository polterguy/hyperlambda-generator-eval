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
    teams = ET.Element("teams")
    for row in soup.select("tr.team"):
        name = row.select_one("td.name")
        wins = row.select_one("td.wins")
        if name is None or wins is None:
            raise HttpError(502, "A hockey team row is missing its name or wins.")
        team = ET.SubElement(teams, "team")
        ET.SubElement(team, "name").text = name.get_text().strip()
        ET.SubElement(team, "wins").text = wins.get_text().strip()

    destination = Path(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.xml")
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(teams).write(destination, encoding="utf-8", xml_declaration=True)
    return {"count": len(teams)}
