import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch the books page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    return [
        anchor["title"]
        for heading in soup.find_all("h3")
        if (anchor := heading.find("a")) and anchor.has_attr("title")
    ]
