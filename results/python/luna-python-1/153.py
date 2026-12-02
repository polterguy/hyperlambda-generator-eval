import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Unable to fetch quotes page") from exc

    soup = BeautifulSoup(page.text, "html.parser")
    return {"count": len(soup.find_all("div", class_="quote"))}
