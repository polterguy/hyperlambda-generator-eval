import requests
from bs4 import BeautifulSoup
from xml.etree import ElementTree

from runtime import HttpError


def handle(args, request, response):
    sitemap_url = "https://crawler-test.com/test_sitemap.xml"

    try:
        sitemap_response = requests.get(sitemap_url, timeout=30)
        sitemap_response.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to download sitemap: {exc}")

    try:
        root = ElementTree.fromstring(sitemap_response.content)
    except ElementTree.ParseError as exc:
        raise HttpError(502, f"Failed to parse sitemap: {exc}")

    titles = []
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] != "loc" or not element.text:
            continue

        page_url = element.text.strip()
        if "/sitemap/only_in_sitemap/" not in page_url:
            continue

        try:
            page_response = requests.get(page_url, timeout=30)
            page_response.raise_for_status()
        except requests.RequestException as exc:
            raise HttpError(502, f"Failed to download page: {exc}")

        soup = BeautifulSoup(page_response.content, "html.parser")
        title = soup.find("title")
        titles.append(title.get_text().strip() if title else "")

    return titles
