import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    payload = {
        "customer": {"name": "Ada"},
        "items": [
            {"sku": "A-1", "qty": 2},
            {"sku": "B-7", "qty": 1},
        ],
    }

    try:
        r = requests.post(ECHO_URL, json=payload, timeout=30)
        r.raise_for_status()
    except requests.RequestException as exc:
        raise HttpError(502, f"Echo endpoint request failed: {exc}")

    try:
        echoed = r.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return valid JSON")

    body = echoed.get("body") or {}
    customer = body.get("customer") or {}
    items = body.get("items") or []

    return {
        "customer": customer.get("name"),
        "items": len(items),
    }
