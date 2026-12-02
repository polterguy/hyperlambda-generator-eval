import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=20)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Failed to fetch the books page")

    soup = BeautifulSoup(page.text, "html.parser")
    return [
        anchor["title"]
        for anchor in soup.select("h3 a[title]")
    ]
