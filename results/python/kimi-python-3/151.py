import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://books.toscrape.com/"


def handle(args, request, response):
    try:
        http_response = requests.get(URL, timeout=30)
        http_response.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(http_response.text, "lxml")

    titles = []
    for h3 in soup.find_all("h3"):
        anchor = h3.find("a")
        if anchor is not None and anchor.has_attr("title"):
            titles.append(anchor["title"])

    log("info", "Extracted book titles", count=len(titles))
    return titles
