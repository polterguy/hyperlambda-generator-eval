import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    sitemap_response = requests.get(
        "https://crawler-test.com/test_sitemap.xml", timeout=30
    )
    sitemap_response.raise_for_status()
    root = ET.fromstring(sitemap_response.content)

    titles = []
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] != "loc":
            continue

        address = "".join(element.itertext()).strip()
        if "/sitemap/only_in_sitemap/" not in address:
            continue

        page_response = requests.get(address, timeout=30)
        page_response.raise_for_status()
        soup = BeautifulSoup(page_response.content, "html.parser")
        title = soup.find("title")
        titles.append(title.get_text().strip() if title else "")

    return titles
