import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch books page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    return {"count": len(soup.find_all("article"))}
