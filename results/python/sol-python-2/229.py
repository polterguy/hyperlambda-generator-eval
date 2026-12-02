import requests
from markdownify import markdownify
from runtime import HttpError


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/page"
    try:
        page = requests.get(url, timeout=10, allow_redirects=False)
        if not 200 <= page.status_code < 300:
            raise HttpError(502, "The HTML page could not be fetched.")
    except requests.RequestException as exc:
        raise HttpError(502, "The HTML page could not be fetched.") from exc

    return markdownify(page.text)
