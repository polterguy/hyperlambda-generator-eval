from bs4 import BeautifulSoup
import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch quotes page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    quote = soup.select_one("span.text")
    if quote is None:
        raise HttpError(502, "No quote found on the page")

    return {"quote": quote.get_text()}
