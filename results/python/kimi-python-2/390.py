import requests
from bs4 import BeautifulSoup

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: url")

    try:
        resp = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; meta-description-fetcher)"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to download page: {exc}")

    soup = BeautifulSoup(resp.text, "html.parser")
    tag = soup.find(
        "meta",
        attrs={"name": lambda v: isinstance(v, str) and v.lower() == "description"},
    )
    if tag is None or not tag.has_attr("content"):
        raise HttpError(404, "No meta element with name 'description' found")

    return tag["content"]
