import requests
from bs4 import BeautifulSoup

from runtime import HttpError

URL = "https://quotes.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch quotes page", error=str(exc))
        raise HttpError(502, "Failed to fetch the quotes page.")

    soup = BeautifulSoup(resp.text, "lxml")
    authors = [small.get_text(strip=True) for small in soup.find_all("small", class_="author")]
    return authors
