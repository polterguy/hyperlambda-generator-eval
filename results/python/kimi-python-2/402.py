import requests
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"
FILTER = "/sitemap/only_in_sitemap/"


def handle(args, request, response):
    r = requests.get(SITEMAP_URL, timeout=30)
    r.raise_for_status()

    root = ET.fromstring(r.content)

    urls = []
    for loc in root.iter():
        if loc.tag.rsplit("}", 1)[-1] == "loc" and loc.text:
            url = loc.text.strip()
            if FILTER in url:
                urls.append(url)

    titles = []
    for url in urls:
        page = requests.get(url, timeout=30)
        page.raise_for_status()
        soup = BeautifulSoup(page.text, "html.parser")
        title = soup.find("title")
        titles.append(title.get_text(strip=True) if title else "")

    return titles
