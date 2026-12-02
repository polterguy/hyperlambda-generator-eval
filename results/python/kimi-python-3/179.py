import os
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://quotes.toscrape.com/"
OUTPUT_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.xml"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    root = ET.Element("quotes")
    count = 0
    for div in soup.find_all("div", class_="quote"):
        author_el = div.find("small", class_="author")
        text_el = div.find("span", class_="text")

        quote_el = ET.SubElement(root, "quote")
        author = ET.SubElement(quote_el, "author")
        author.text = author_el.get_text() if author_el else ""
        text = ET.SubElement(quote_el, "text")
        text.text = text_el.get_text() if text_el else ""
        count += 1

    ET.indent(root)
    real_path = path(OUTPUT_PATH)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    ET.ElementTree(root).write(real_path, encoding="utf-8", xml_declaration=True)

    return {"count": count}
