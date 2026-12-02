import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, log

URL = "https://books.toscrape.com/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/book-titles.xml"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    titles = []
    for h3 in soup.find_all("h3"):
        anchor = h3.find("a")
        if anchor is not None and anchor.has_attr("title"):
            titles.append(anchor["title"])

    root = ET.Element("books")
    for title in titles:
        book = ET.SubElement(root, "book")
        book.text = title

    xml_data = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    real_path = path(OUTPUT_FILE)
    with open(real_path, "wb") as fh:
        fh.write(xml_data)

    log("info", "wrote book titles", file=OUTPUT_FILE, count=len(titles))

    return {"count": len(titles)}
