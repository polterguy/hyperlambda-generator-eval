import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://quotes.toscrape.com/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.xml"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}")

    soup = BeautifulSoup(resp.text, "lxml")

    root = ET.Element("quotes")
    count = 0
    for quote_div in soup.select("div.quote"):
        author_el = quote_div.select_one("small.author")
        text_el = quote_div.select_one("span.text")

        quote_el = ET.SubElement(root, "quote")
        author_child = ET.SubElement(quote_el, "author")
        author_child.text = author_el.get_text(strip=True) if author_el else ""
        text_child = ET.SubElement(quote_el, "text")
        text_child.text = text_el.get_text(strip=True) if text_el else ""
        count += 1

    ET.indent(root, space="  ")
    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    real_path = path(OUTPUT_FILE)
    with open(real_path, "wb") as f:
        f.write(xml_bytes)

    log("info", "Wrote quotes XML", file=virtual(real_path), count=count)
    return {"count": count}
