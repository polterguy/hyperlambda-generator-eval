import os
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://books.toscrape.com/"
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as e:
        raise HttpError(502, f"Failed to fetch {url}: {e}")

    soup = BeautifulSoup(resp.text, "lxml")

    titles = []
    for h3 in soup.find_all("h3"):
        a = h3.find("a")
        if a is not None and a.has_attr("title"):
            titles.append(a["title"])

    root = ET.Element("books")
    for title in titles:
        book = ET.SubElement(root, "book")
        book.text = title

    xml_data = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/book-titles.xml")
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(xml_data)

    log("info", "Wrote book titles XML", count=len(titles), file=file_path)

    return {"count": len(titles)}
