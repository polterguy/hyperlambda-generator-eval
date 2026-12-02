import os
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch quotes page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    root = ET.Element("quotes")
    count = 0

    for quote in soup.select("div.quote"):
        author_element = quote.select_one("small.author")
        text_element = quote.select_one("span.text")
        if author_element is None or text_element is None:
            continue

        item = ET.SubElement(root, "quote")
        ET.SubElement(item, "author").text = author_element.get_text(strip=True)
        ET.SubElement(item, "text").text = text_element.get_text(strip=True)
        count += 1

    xml_data = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.xml"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "wb") as output_file:
        output_file.write(xml_data)

    return {"count": count}
