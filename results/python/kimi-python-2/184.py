import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, log

URL = "https://www.scrapethissite.com/pages/forms/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/hockey.xml"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", error=str(exc))
        raise HttpError(502, f"Failed to fetch page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    root = ET.Element("teams")
    count = 0
    for row in soup.select("tr.team"):
        name_td = row.select_one("td.name")
        wins_td = row.select_one("td.wins")
        if name_td is None or wins_td is None:
            continue
        team_el = ET.SubElement(root, "team")
        ET.SubElement(team_el, "name").text = name_td.get_text(strip=True)
        ET.SubElement(team_el, "wins").text = wins_td.get_text(strip=True)
        count += 1

    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    real_path = path(OUTPUT_FILE)
    with open(real_path, "wb") as f:
        f.write(xml_bytes)

    log("info", "Wrote hockey XML", file=OUTPUT_FILE, count=count)
    return {"count": count}
