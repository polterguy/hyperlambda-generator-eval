import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/"
    "fine-tune-hyperlambda/generator-eval/fixtures/echo"
)


def handle(args, request, response):
    payload = {
        "customer": {"name": "Ada"},
        "items": [
            {"sku": "A-1", "qty": 2},
            {"sku": "B-7", "qty": 1},
        ],
    }

    resp = requests.post(ECHO_URL, json=payload, timeout=30)
    if resp.status_code != 200:
        raise HttpError(resp.status_code, f"Echo endpoint failed: {resp.text}")

    body = resp.json().get("body", {})
    return {
        "customer": body.get("customer", {}).get("name"),
        "items": len(body.get("items", [])),
    }
