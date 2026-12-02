import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup
from runtime import HttpError


SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"
PAGE_PATH = "/sitemap/only_in_sitemap/"


def handle(args, request, response):
    titles = []
    with requests.Session() as session:
        try:
            sitemap_response = session.get(SITEMAP_URL, timeout=15)
            sitemap_response.raise_for_status()
            sitemap = ET.fromstring(sitemap_response.content)
        except (requests.RequestException, ET.ParseError) as exc:
            raise HttpError(502, "Could not download or parse the sitemap.") from exc

        for loc in sitemap.iter():
            if loc.tag.rsplit("}", 1)[-1] != "loc":
                continue
            url = (loc.text or "").strip()
            if PAGE_PATH not in url:
                continue

            try:
                page = session.get(url, timeout=15)
                page.raise_for_status()
            except requests.RequestException as exc:
                raise HttpError(502, "Could not download a page from the sitemap.") from exc

            title = BeautifulSoup(page.content, "html.parser").find("title")
            if title is None:
                raise HttpError(502, "A page in the sitemap has no title element.")
            titles.append(title.get_text())

    return titles
