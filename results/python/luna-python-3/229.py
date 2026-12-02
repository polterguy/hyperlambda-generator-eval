import requests
from markdownify import markdownify


def handle(args, request, response):
    page = requests.get(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/page",
        timeout=30,
    )
    page.raise_for_status()
    return markdownify(page.text)
