import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=10)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Could not fetch the quotes page.") from None

    quote = BeautifulSoup(page.content, "html.parser").select_one("span.text")
    if quote is None:
        raise HttpError(502, "No quote found on the quotes page.")

    return {"quote": quote.get_text()}
