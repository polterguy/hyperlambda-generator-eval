import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get(
            "https://www.scrapethissite.com/pages/simple/",
            timeout=20,
        )
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the country page") from exc

    soup = BeautifulSoup(page.text, "html.parser")
    return [
        element.get_text().strip()
        for element in soup.select("h3.country-name")
    ]
