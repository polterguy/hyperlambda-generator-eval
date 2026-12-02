import requests
from bs4 import BeautifulSoup

from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=10)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the quotes page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    return [author.get_text(strip=True) for author in soup.select("small.author")]
