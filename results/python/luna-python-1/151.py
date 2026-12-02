import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch books page", error=str(exc))
        raise HttpError(502, "Failed to fetch books page")

    soup = BeautifulSoup(page.text, "html.parser")
    return [
        anchor["title"]
        for heading in soup.find_all("h3")
        for anchor in heading.find_all("a")
        if anchor.has_attr("title")
    ]
