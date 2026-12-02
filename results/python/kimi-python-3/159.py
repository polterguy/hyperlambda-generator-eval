import requests
from bs4 import BeautifulSoup

from runtime import HttpError

URL = "https://quotes.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    first_quote = soup.select_one("div.quote")
    if first_quote is None:
        raise HttpError(502, "No quote found on the page")

    return [tag.get_text() for tag in first_quote.select("a.tag")]
