import requests
from bs4 import BeautifulSoup
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url is required")

    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        raise HttpError(400, "url must use http or https")

    try:
        result = requests.get(url, timeout=15)
        result.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download the page")

    soup = BeautifulSoup(result.text, "html.parser")
    title = soup.find("title")
    return title.get_text().strip() if title else ""
