import requests
from markdownify import markdownify
from runtime import HttpError


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/page"
    result = requests.get(url, timeout=30)

    if not result.ok:
        raise HttpError(result.status_code, "Could not fetch the HTML page")

    return markdownify(result.text)
