import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get(
            "https://www.scrapethissite.com/pages/simple/", timeout=15
        )
        page.raise_for_status()
    except requests.Timeout as exc:
        raise HttpError(504, "The country page took too long to respond.") from exc
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the country page.") from exc

    soup = BeautifulSoup(page.content, "html.parser")
    return [heading.get_text().strip() for heading in soup.select("h3.country-name")]
