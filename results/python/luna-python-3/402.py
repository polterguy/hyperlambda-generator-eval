import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    sitemap_url = "https://crawler-test.com/test_sitemap.xml"

    try:
        sitemap_response = requests.get(sitemap_url, timeout=30)
        sitemap_response.raise_for_status()
        root = ET.fromstring(sitemap_response.content)
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to download sitemap: {exc}")
    except ET.ParseError as exc:
        raise HttpError(502, f"Failed to parse sitemap: {exc}")

    addresses = [
        element.text.strip()
        for element in root.iter()
        if element.tag.rsplit("}", 1)[-1] == "loc"
        and element.text
        and "/sitemap/only_in_sitemap/" in element.text
    ]

    titles = []
    for address in addresses:
        try:
            page_response = requests.get(address, timeout=30)
            page_response.raise_for_status()
        except requests.RequestException as exc:
            raise HttpError(502, f"Failed to download page: {exc}")

        soup = BeautifulSoup(page_response.content, "lxml")
        titles.append(soup.title.get_text(strip=True) if soup.title else "")

    return titles
