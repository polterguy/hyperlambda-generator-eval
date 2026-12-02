import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log


def handle(args, request, response):
    url = args.get("url")
    if url is None:
        raise HttpError(400, "missing mandatory argument: url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "argument 'url' must be a non-empty string")

    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        raise HttpError(400, "argument 'url' must be an absolute http(s) URL")

    try:
        page = requests.get(
            url,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0 (compatible; title-fetcher/1.0)"},
        )
        page.raise_for_status()
    except requests.exceptions.RequestException as exc:
        log("error", "failed to download page", url=url, error=str(exc))
        raise HttpError(502, f"failed to download page at url: {exc}")

    soup = BeautifulSoup(page.text, "html.parser")
    title_tag = soup.find("title")
    if title_tag is None:
        return ""

    return title_tag.get_text().strip()
