import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=20)
        page.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to fetch the books page")

    soup = BeautifulSoup(page.text, "html.parser")
    heading = soup.find("h3")
    anchor = heading.find("a") if heading else None
    price = heading.find_next("p", class_="price_color") if heading else None

    if anchor is None or price is None:
        raise HttpError(502, "The expected book details were not found")

    return {
        "title": anchor.get("title"),
        "price": price.get_text(strip=True),
    }
