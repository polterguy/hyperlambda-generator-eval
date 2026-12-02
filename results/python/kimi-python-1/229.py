import requests
import html2text

from runtime import HttpError, path, virtual, db_path, log

URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/page"


def handle(args, request, response):
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch page: {exc}")

    converter = html2text.HTML2Text()
    converter.body_width = 0
    markdown = converter.handle(resp.text)

    return markdown.strip()
