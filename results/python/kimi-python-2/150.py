from runtime import HttpError, log

import requests
from bs4 import BeautifulSoup

URL = "https://books.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    articles = soup.find_all("article")
    count = len(articles)
    log("info", "counted books", url=URL, count=count)
    return {"count": count}
