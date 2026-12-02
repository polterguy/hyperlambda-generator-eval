import requests
from bs4 import BeautifulSoup

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "Missing or invalid mandatory argument: url")

    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise HttpError(400, "Invalid url: must start with http:// or https://")

    try:
        resp = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
    except requests.exceptions.RequestException as exc:
        raise HttpError(502, f"Failed to download page: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    meta = soup.find("meta", attrs={"name": "description"})
    if meta is None or not meta.has_attr("content"):
        raise HttpError(404, "No meta element with name 'description' found")

    return meta["content"]
