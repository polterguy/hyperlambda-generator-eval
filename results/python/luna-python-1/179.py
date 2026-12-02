import os
import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=30)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Failed to fetch quotes page")

    from xml.etree import ElementTree as ET

    soup = BeautifulSoup(page.text, "html.parser")
    root = ET.Element("quotes")

    quotes = soup.select("div.quote")
    for item in quotes:
        quote = ET.SubElement(root, "quote")
        author = item.select_one("small.author")
        text = item.select_one("span.text")
        ET.SubElement(quote, "author").text = author.get_text() if author else ""
        ET.SubElement(quote, "text").text = text.get_text() if text else ""

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.xml"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    ET.ElementTree(root).write(output_path, encoding="utf-8", xml_declaration=True)

    return {"count": len(quotes)}
