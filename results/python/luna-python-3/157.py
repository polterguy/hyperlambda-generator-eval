import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    page = requests.get("https://quotes.toscrape.com/")
    page.raise_for_status()
    soup = BeautifulSoup(page.text, "html.parser")
    quote = soup.select_one("span.text")
    if quote is None:
        raise HttpError(502, "No quote found on the page")
    return {"quote": quote.get_text()}
