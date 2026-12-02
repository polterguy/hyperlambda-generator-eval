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

    soup = BeautifulSoup(page.content, "html.parser")
    root = ET.Element("quotes")

    for item in soup.select("div.quote"):
        author = item.select_one("small.author")
        text = item.select_one("span.text")
        if author is None or text is None:
            raise HttpError(502, "A quote on the page is missing its author or text.")

        quote = ET.SubElement(root, "quote")
        ET.SubElement(quote, "author").text = author.get_text(strip=True)
        ET.SubElement(quote, "text").text = text.get_text(strip=True)

    ET.ElementTree(root).write(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.xml"),
        encoding="utf-8",
        xml_declaration=True,
    )
    return {"count": len(root)}
