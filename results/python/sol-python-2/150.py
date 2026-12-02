import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the books page.") from exc

    html = BeautifulSoup(page.content, "html.parser")
    return {"count": len(html.find_all("article"))}
