import requests
from markdownify import markdownify

from runtime import HttpError

PAGE_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/page"
)


def handle(args, request, response):
    try:
        resp = requests.get(PAGE_URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch the page: {exc}")

    return markdownify(resp.text)
