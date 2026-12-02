from runtime import HttpError, path, virtual, db_path, log

import os
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

URL = "https://www.scrapethissite.com/pages/forms/"
OUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.xml"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    root = ET.Element("teams")
    count = 0
    for row in soup.select("tr.team"):
        name_td = row.select_one("td.name")
        wins_td = row.select_one("td.wins")
        name = name_td.get_text().strip() if name_td is not None else ""
        wins = wins_td.get_text().strip() if wins_td is not None else ""

        team_el = ET.SubElement(root, "team")
        ET.SubElement(team_el, "name").text = name
        ET.SubElement(team_el, "wins").text = wins
        count += 1

    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    real_path = path(OUT_FILE)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "wb") as f:
        f.write(xml_bytes)

    log("info", "Wrote hockey XML", count=count, file=OUT_FILE)

    return {"count": count}
