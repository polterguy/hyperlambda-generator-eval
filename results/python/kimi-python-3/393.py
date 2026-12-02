import requests
from bs4 import BeautifulSoup

from runtime import HttpError, log

URL = "https://crawler-test.com/links/nofollow_and_follow_link"


def handle(args, request, response):
    try:
        resp = requests.get(
            URL,
            timeout=30,
            headers={"User-Agent": "Mozilla/5.0 (compatible; link-counter/1.0)"},
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "failed to download page", url=URL, error=str(exc))
        raise HttpError(502, f"Could not download {URL}")

    soup = BeautifulSoup(resp.text, "lxml")

    nofollow = 0
    followed = 0
    for link in soup.find_all("a"):
        rel = link.get("rel") or []
        if isinstance(rel, str):
            rel = rel.split()
        if any(value.lower() == "nofollow" for value in rel):
            nofollow += 1
        else:
            followed += 1

    log("info", "counted links", nofollow=nofollow, followed=followed)
    return {"nofollow": nofollow, "followed": followed}
