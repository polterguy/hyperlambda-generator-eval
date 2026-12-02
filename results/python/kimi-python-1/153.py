import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://quotes.toscrape.com/"
    try:
        res = requests.get(url, timeout=30)
        res.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", url=url, error=str(exc))
        raise HttpError(502, f"Failed to fetch {url}")

    soup = BeautifulSoup(res.text, "lxml")
    quotes = soup.find_all("div", class_="quote")

    return {"count": len(quotes)}
