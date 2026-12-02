import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://books.toscrape.com/"


def handle(args, request, response):
    try:
        page = requests.get(URL, timeout=20)
        page.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch page", url=URL, error=str(exc))
        raise HttpError(502, f"Failed to fetch {URL}")

    soup = BeautifulSoup(page.text, "lxml")

    h3 = soup.find("h3")
    if h3 is None:
        raise HttpError(502, "No h3 element found on the page")

    anchor = h3.find("a")
    if anchor is None or not anchor.has_attr("title"):
        raise HttpError(502, "The first h3 contains no anchor with a title attribute")

    price_element = h3.find_next("p", class_="price_color")
    if price_element is None:
        raise HttpError(502, "No following p element with class price_color found")

    return {
        "title": anchor["title"],
        "price": price_element.get_text(strip=True),
    }
