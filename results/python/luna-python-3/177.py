import os
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path


def handle(args, request, response):
    try:
        result = requests.get("https://books.toscrape.com/", timeout=30)
        result.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch books page: {exc}")

    soup = BeautifulSoup(result.text, "html.parser")
    titles = [
        anchor.get("title")
        for anchor in soup.select("h3 a[title]")
        if anchor.get("title") is not None
    ]

    root = ET.Element("books")
    for title in titles:
        book = ET.SubElement(root, "book")
        book.text = title

    destination = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/book-titles.xml"
    )
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    ET.ElementTree(root).write(destination, encoding="utf-8", xml_declaration=True)

    return {"count": len(titles)}
