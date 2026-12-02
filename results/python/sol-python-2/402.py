import xml.etree.ElementTree as ET
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup

from runtime import HttpError


SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"
PAGE_MARKER = "/sitemap/only_in_sitemap/"


def handle(args, request, response):
    titles = []
    try:
        with requests.Session() as session:
            sitemap = session.get(SITEMAP_URL, timeout=15)
            sitemap.raise_for_status()
            root = ET.fromstring(sitemap.content)

            for element in root.iter():
                if element.tag.rsplit("}", 1)[-1] != "loc":
                    continue
                address = (element.text or "").strip()
                if PAGE_MARKER not in address:
                    continue

                url = urljoin(sitemap.url, address)
                if urlsplit(url).scheme not in {"http", "https"}:
                    raise HttpError(502, "The sitemap contains an unsupported page URL.")

                page = session.get(url, timeout=15)
                page.raise_for_status()
                title = BeautifulSoup(page.content, "html.parser").find("title")
                titles.append(title.get_text().strip() if title is not None else "")
    except requests.RequestException as exc:
        raise HttpError(502, "Could not download the sitemap or one of its pages.") from exc
    except ET.ParseError as exc:
        raise HttpError(502, "The sitemap is not valid XML.") from exc

    return titles
