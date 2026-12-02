import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to fetch quotes page")

    soup = BeautifulSoup(page.text, "html.parser")
    quote = soup.select_one("div.quote")
    if quote is None:
        raise HttpError(502, "No quotes found on the page")

    return [tag.get_text(strip=True) for tag in quote.select("a.tag")]
