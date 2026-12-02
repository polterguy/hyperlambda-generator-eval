from pathlib import Path
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch books page", error=str(exc))
        raise HttpError(502, "Failed to fetch books page")

    soup = BeautifulSoup(page.text, "html.parser")
    root = ET.Element("books")
    count = 0

    for heading in soup.find_all("h3"):
        anchor = heading.find("a")
        if anchor is not None and anchor.has_attr("title"):
            ET.SubElement(root, "book").text = anchor["title"]
            count += 1

    xml_data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    output_path = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/book-titles.xml"))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(xml_data)

    return {"count": count}
