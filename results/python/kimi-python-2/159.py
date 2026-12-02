import requests
from bs4 import BeautifulSoup

from runtime import HttpError, path, virtual, db_path, log

URL = "https://quotes.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch the page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")

    first_quote = soup.select_one("div.quote")
    if first_quote is None:
        raise HttpError(502, "No quote found on the fetched page")

    return [a.get_text(strip=True) for a in first_quote.select("a.tag")]
