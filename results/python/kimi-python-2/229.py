import requests
import html2text

from runtime import HttpError

URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/page"
)


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch the page: {exc}")

    if resp.status_code != 200:
        raise HttpError(502, f"Fetching the page returned status {resp.status_code}")

    converter = html2text.HTML2Text()
    converter.ignore_links = False
    converter.ignore_images = False
    markdown = converter.handle(resp.text)

    return markdown
