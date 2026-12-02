import os
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, log


def handle(args, request, response):
    url = "https://books.toscrape.com/"
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {url}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    root = ET.Element("books")
    count = 0
    for h3 in soup.find_all("h3"):
        anchor = h3.find("a")
        if anchor is None:
            continue
        title = anchor.get("title")
        if not title:
            continue
        book = ET.SubElement(root, "book")
        book.text = title
        count += 1

    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/book-titles.xml")
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "wb") as fh:
        fh.write(xml_bytes)

    log("info", "Wrote book titles XML", count=count)
    return {"count": count}
