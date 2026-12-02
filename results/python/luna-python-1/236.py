import requests

from runtime import HttpError


def handle(args, request, response):
    payload = {
        "customer": {"name": "Ada"},
        "items": [
            {"sku": "A-1", "qty": 2},
            {"sku": "B-7", "qty": 1},
        ],
    }

    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
    try:
        result = requests.post(url, json=payload, timeout=30)
        result.raise_for_status()
        data = result.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Echo endpoint request failed") from exc
    except ValueError as exc:
        raise HttpError(502, "Echo endpoint returned invalid JSON") from exc

    body = data.get("body", {})
    items = body.get("items", [])
    return {
        "customer": body.get("customer", {}).get("name"),
        "items": len(items),
    }
