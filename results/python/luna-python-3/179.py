import os
import requests
from bs4 import BeautifulSoup
from xml.etree import ElementTree as ET
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://quotes.toscrape.com/"
    try:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch quotes page", error=str(exc))
        raise HttpError(502, "Failed to fetch quotes page")

    soup = BeautifulSoup(page.text, "html.parser")
    root = ET.Element("quotes")

    quotes = soup.select("div.quote")
    for item in quotes:
        author_node = item.select_one("small.author")
        text_node = item.select_one("span.text")
        quote = ET.SubElement(root, "quote")
        ET.SubElement(quote, "author").text = author_node.get_text(strip=True) if author_node else ""
        ET.SubElement(quote, "text").text = text_node.get_text(strip=True) if text_node else ""

    xml_data = ET.tostring(root, encoding="unicode", xml_declaration=True)
    output_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/quotes.xml")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as file:
        file.write(xml_data)

    return {"count": len(quotes)}
