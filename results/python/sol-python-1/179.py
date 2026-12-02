from pathlib import Path
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the quotes page.") from exc

    soup = BeautifulSoup(page.content, "html.parser", from_encoding=page.encoding)
    root = ET.Element("quotes")
    for item in soup.select("div.quote"):
        author = item.select_one("small.author")
        text = item.select_one("span.text")
        if author is None or text is None:
            raise HttpError(502, "The quotes page contains an incomplete quote.")
        quote = ET.SubElement(root, "quote")
        ET.SubElement(quote, "author").text = author.get_text()
        ET.SubElement(quote, "text").text = text.get_text()

    destination = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.xml"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(destination, encoding="utf-8", xml_declaration=True)
    return {"count": len(root)}
