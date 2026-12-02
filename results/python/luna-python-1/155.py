import requests
from bs4 import BeautifulSoup


def handle(args, request, response):
    try:
        page = requests.get(
            "https://www.scrapethissite.com/pages/simple/",
            timeout=20,
        )
        page.raise_for_status()
    except requests.RequestException as exc:
        from runtime import HttpError
        raise HttpError(502, f"Failed to fetch the page: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    return {"count": len(soup.select("h3.country-name"))}
