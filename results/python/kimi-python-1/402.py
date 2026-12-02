import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"
PATH_FRAGMENT = "/sitemap/only_in_sitemap/"


def handle(args, request, response):
    # Download and parse the XML sitemap.
    resp = requests.get(SITEMAP_URL, timeout=30)
    resp.raise_for_status()
    root = ET.fromstring(resp.content)

    # Collect all [loc] URLs, ignoring XML namespaces, in document order.
    urls = []
    for el in root.iter():
        local_name = el.tag.rsplit("}", 1)[-1]
        if local_name == "loc" and el.text:
            urls.append(el.text.strip())

    # Download matching pages and extract their title text.
    titles = []
    for url in urls:
        if PATH_FRAGMENT not in url:
            continue
        page = requests.get(url, timeout=30)
        page.raise_for_status()
        soup = BeautifulSoup(page.content, "lxml")
        if soup.title is not None:
            titles.append(soup.title.get_text())

    log("info", "Extracted titles from sitemap pages", count=len(titles))
    return titles
