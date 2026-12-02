import xml.etree.ElementTree as ET
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the book listing.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    books = ET.Element("books")
    for anchor in soup.select("article.product_pod h3 a[title]"):
        ET.SubElement(books, "book").text = anchor["title"]

    destination = Path(path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/book-titles.xml"
    ))
    destination.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(books).write(destination, encoding="utf-8", xml_declaration=True)
    return {"count": len(books)}
