import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    try:
        page = requests.get("https://books.toscrape.com/", timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the book listing.") from exc

    soup = BeautifulSoup(page.content, "html.parser", from_encoding="utf-8")
    heading = soup.find("h3")
    anchor = heading.find("a") if heading is not None else None
    price = heading.find_next("p", class_="price_color") if heading is not None else None

    if anchor is None or not anchor.has_attr("title") or price is None:
        raise HttpError(502, "The book listing did not contain the expected title and price.")

    return {"title": anchor["title"], "price": price.get_text(strip=True)}
