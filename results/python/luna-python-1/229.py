import requests
from markdownify import markdownify


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/page"
    result = requests.get(url, timeout=30)
    result.raise_for_status()
    return markdownify(result.text)
