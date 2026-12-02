import requests
from bs4 import BeautifulSoup
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "https://quotes.toscrape.com/"

    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to fetch page", url=url, error=str(exc))
        raise HttpError(502, f"Failed to fetch {url}")

    soup = BeautifulSoup(resp.text, "lxml")
    span = soup.find("span", class_="text")
    if span is None:
        raise HttpError(502, "No quote text found on the page")

    return {"quote": span.get_text()}
