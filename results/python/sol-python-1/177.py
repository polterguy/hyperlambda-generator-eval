import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch Books to Scrape.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    books = ET.Element("books")
    for anchor in soup.select("article.product_pod h3 a[title]"):
        ET.SubElement(books, "book").text = anchor["title"]

    ET.ElementTree(books).write(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/book-titles.xml"),
        encoding="utf-8",
        xml_declaration=True,
    )
    return {"count": len(books)}
