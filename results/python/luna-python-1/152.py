from bs4 import BeautifulSoup
import requests

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Could not fetch the quotes page")

    soup = BeautifulSoup(page.text, "html.parser")
    return [author.get_text(strip=True) for author in soup.select("small.author")]
