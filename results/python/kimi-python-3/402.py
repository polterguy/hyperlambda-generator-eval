import requests
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

from runtime import HttpError, log

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"
FILTER_SUBSTRING = "/sitemap/only_in_sitemap/"


def _loc_urls(xml_text):
    root = ET.fromstring(xml_text)
    urls = []
    for loc in root.iter():
        if loc.tag.split("}")[-1] == "loc" and loc.text:
            urls.append(loc.text.strip())
    return urls


def handle(args, request, response):
    try:
        sitemap_response = requests.get(SITEMAP_URL, timeout=30)
        sitemap_response.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to download sitemap", error=str(exc))
        raise HttpError(502, f"failed to download sitemap: {exc}")

    try:
        urls = _loc_urls(sitemap_response.text)
    except ET.ParseError as exc:
        log("error", "failed to parse sitemap", error=str(exc))
        raise HttpError(502, f"failed to parse sitemap: {exc}")

    titles = []
    for url in urls:
        if FILTER_SUBSTRING not in url:
            continue
        try:
            page_response = requests.get(url, timeout=30)
            page_response.raise_for_status()
        except requests.RequestException as exc:
            log("error", "failed to download page", url=url, error=str(exc))
            raise HttpError(502, f"failed to download page {url}: {exc}")
        soup = BeautifulSoup(page_response.text, "lxml")
        title_tag = soup.find("title")
        titles.append(title_tag.get_text() if title_tag else "")

    return titles
