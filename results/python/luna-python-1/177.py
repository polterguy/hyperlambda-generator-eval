from pathlib import Path
import requests
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET

from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch books page: {exc}")

    soup = BeautifulSoup(page.content, "html.parser")
    titles = [
        anchor.get("title")
        for anchor in soup.select("h3 a[title]")
    ]

    root = ET.Element("books")
    for title in titles:
        book = ET.SubElement(root, "book")
        book.text = title

    output_path = Path(path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/book-titles.xml"
    ))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(output_path, encoding="utf-8", xml_declaration=True)

    return {"count": len(titles)}
