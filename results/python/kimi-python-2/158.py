import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://books.toscrape.com/catalogue/page-2.html"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch the page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    count = len(soup.find_all("article"))

    log("info", "counted books on page", url=URL, count=count)
    return {"count": count}
