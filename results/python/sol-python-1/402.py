import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup
from runtime import HttpError


SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"
PAGE_PATH = "/sitemap/only_in_sitemap/"


def download(session, url):
    try:
        result = session.get(url, timeout=(5, 20))
        result.raise_for_status()
        return result
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download the sitemap or a listed page.") from exc


def handle(args, request, response):
    with requests.Session() as session:
        sitemap = download(session, SITEMAP_URL)
        try:
            root = ET.fromstring(sitemap.content)
        except ET.ParseError as exc:
            raise HttpError(502, "The sitemap is not valid XML.") from exc

        titles = []
        for location in root.iter():
            if location.tag.rsplit("}", 1)[-1] != "loc":
                continue
            url = (location.text or "").strip()
            if PAGE_PATH not in url:
                continue

            page = download(session, url)
            soup = BeautifulSoup(page.content, "html.parser")
            title = soup.find("title")
            if title is None:
                raise HttpError(502, "A listed page has no title element.")
            titles.append(title.get_text())

        return titles
