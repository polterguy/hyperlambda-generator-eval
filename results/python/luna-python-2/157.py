import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch quotes page", error=str(exc))
        raise HttpError(502, "Unable to fetch the quotes page")

    soup = BeautifulSoup(page.text, "html.parser")
    quote = soup.select_one("span.text")
    if quote is None:
        raise HttpError(502, "No quote was found on the page")

    return {"quote": quote.get_text()}
