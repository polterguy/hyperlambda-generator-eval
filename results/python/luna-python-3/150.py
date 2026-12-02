import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        from runtime import HttpError
        raise HttpError(502, "Could not fetch the books page") from exc

    soup = BeautifulSoup(page.text, "html.parser")
    return {"count": len(soup.find_all("article"))}
