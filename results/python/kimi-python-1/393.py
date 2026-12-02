import requests
from bs4 import BeautifulSoup

URL = "https://crawler-test.com/links/nofollow_and_follow_link"


def handle(args, request, response):
    html = requests.get(URL, timeout=30).text
    soup = BeautifulSoup(html, "lxml")

    nofollow = 0
    followed = 0
    for a in soup.find_all("a"):
        rel = a.get("rel")
        if rel and "nofollow" in rel:
            nofollow += 1
        else:
            followed += 1

    return {"nofollow": nofollow, "followed": followed}
