import os
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path

URL = "https://www.scrapethissite.com/pages/forms/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.xml"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        raise HttpError(502, f"Failed to fetch {URL}: {e}")

    soup = BeautifulSoup(resp.text, "lxml")

    root = ET.Element("teams")
    count = 0

    for row in soup.select("tr.team"):
        name_td = row.select_one("td.name")
        wins_td = row.select_one("td.wins")
        name = name_td.get_text().strip() if name_td else ""
        wins = wins_td.get_text().strip() if wins_td else ""

        team_el = ET.SubElement(root, "team")
        name_el = ET.SubElement(team_el, "name")
        name_el.text = name
        wins_el = ET.SubElement(team_el, "wins")
        wins_el.text = wins
        count += 1

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")

    real_path = path(OUTPUT_FILE)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    tree.write(real_path, encoding="utf-8", xml_declaration=True)

    return {"count": count}
