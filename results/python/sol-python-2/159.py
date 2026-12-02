import requests
from bs4 import BeautifulSoup

from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=10)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the quotes page.") from exc

    first_quote = BeautifulSoup(page.content, "html.parser").select_one(".quote")
    if first_quote is None:
        raise HttpError(502, "No quote found on the page.")

    return [anchor.get_text(strip=True) for anchor in first_quote.select("a.tag")]
