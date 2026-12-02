import requests
from markdownify import markdownify
from runtime import HttpError


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/page"
    try:
        page = requests.get(url, timeout=15)
        page.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch the HTML page.") from exc

    return markdownify(page.text)
