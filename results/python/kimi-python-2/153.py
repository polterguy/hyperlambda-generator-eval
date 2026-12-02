from runtime import HttpError, path, virtual, db_path, log

import requests
from bs4 import BeautifulSoup

URL = "https://quotes.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    quotes = soup.find_all("div", class_="quote")

    return {"count": len(quotes)}
