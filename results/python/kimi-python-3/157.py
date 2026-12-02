import requests
from bs4 import BeautifulSoup

from runtime import HttpError

URL = "https://quotes.toscrape.com/"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"failed to fetch page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    span = soup.find("span", class_="text")
    if span is None:
        raise HttpError(502, "no quote found on the page")

    return {"quote": span.get_text()}
