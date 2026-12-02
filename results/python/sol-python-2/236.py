import requests

from runtime import HttpError


def handle(args, request, response):
    url = (
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
        "generator-eval/fixtures/echo"
    )
    payload = {
        "customer": {"name": "Ada"},
        "items": [{"sku": "A-1", "qty": 2}, {"sku": "B-7", "qty": 1}],
    }

    try:
        reply = requests.post(url, json=payload, timeout=10, allow_redirects=False)
    except requests.Timeout:
        raise HttpError(504, "The echo endpoint timed out.") from None
    except requests.RequestException:
        raise HttpError(502, "Could not reach the echo endpoint.") from None

    if not 200 <= reply.status_code < 300:
        raise HttpError(502, "The echo endpoint returned an unsuccessful status.")

    try:
        body = reply.json()["body"]
        name = body["customer"]["name"]
        items = body["items"]
        if not isinstance(name, str) or not isinstance(items, list):
            raise TypeError
    except (ValueError, KeyError, TypeError):
        raise HttpError(502, "The echo endpoint returned an invalid response.") from None

    return {"customer": name, "items": len(items)}
