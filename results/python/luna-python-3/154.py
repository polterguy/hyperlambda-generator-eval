import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    url = "https://www.scrapethissite.com/pages/simple/"
    try:
        page = requests.get(url, timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not fetch the country page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    return [
        element.get_text().strip()
        for element in soup.select("h3.country-name")
    ]
