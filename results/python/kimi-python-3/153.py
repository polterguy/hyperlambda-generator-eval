import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://quotes.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    quotes = soup.find_all("div", class_="quote")
    count = len(quotes)
    log("info", "Counted quotes", url=URL, count=count)
    return {"count": count}
