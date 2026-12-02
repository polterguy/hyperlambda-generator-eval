import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://quotes.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}")

    soup = BeautifulSoup(resp.text, "lxml")

    first_quote = soup.select_one("div.quote")
    if first_quote is None:
        raise HttpError(502, "No quote found on the page")

    tags = [a.get_text(strip=True) for a in first_quote.select("a.tag")]

    log("info", "extracted tags from first quote", count=len(tags))
    return tags
