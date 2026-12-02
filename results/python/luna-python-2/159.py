import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        page = requests.get("https://quotes.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch quotes page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    first_quote = soup.select_one(".quote")
    if first_quote is None:
        raise HttpError(502, "No quotes found on the page")

    return [tag.get_text(strip=True) for tag in first_quote.select("a.tag")]
