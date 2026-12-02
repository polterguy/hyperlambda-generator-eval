import requests
import yaml
from bs4 import BeautifulSoup

from runtime import HttpError, path

URL = "https://www.scrapethissite.com/pages/simple/"
OUTPUT_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/countries.yaml"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch {URL}: {exc}")

    soup = BeautifulSoup(resp.text, "lxml")
    names = [h3.get_text(strip=True) for h3 in soup.select("h3.country-name")]

    with open(path(OUTPUT_FILE), "w", encoding="utf-8") as f:
        yaml.safe_dump(names, f, allow_unicode=True)

    return {"count": len(names)}
