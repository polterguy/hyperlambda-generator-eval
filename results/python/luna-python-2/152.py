import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the quotes page") from exc

    soup = BeautifulSoup(page.text, "html.parser")
    return [element.get_text(strip=True) for element in soup.select("small.author")]
