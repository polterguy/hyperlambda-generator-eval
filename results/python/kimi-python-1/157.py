import requests
from bs4 import BeautifulSoup

from runtime import HttpError

PAGE_URL = "https://quotes.toscrape.com/"


def handle(args, request, response):
    try:
        page = requests.get(PAGE_URL, timeout=30)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {PAGE_URL}: {exc}")

    soup = BeautifulSoup(page.text, "lxml")
    span = soup.find("span", class_="text")
    if span is None:
        raise HttpError(502, "No quote text found on the page")

    return {"quote": span.get_text()}
