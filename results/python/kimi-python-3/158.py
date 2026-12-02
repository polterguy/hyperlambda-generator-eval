import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://books.toscrape.com/catalogue/page-2.html"


def handle(args, request, response):
    try:
        res = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        res.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(res.text, "lxml")
    articles = soup.find_all("article")
    log("info", "counted books", url=URL, count=len(articles))
    return {"count": len(articles)}
