import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://quotes.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch quotes page", error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}")

    soup = BeautifulSoup(resp.text, "lxml")
    authors = [
        small.get_text(strip=True)
        for small in soup.find_all("small", class_="author")
    ]
    return authors
