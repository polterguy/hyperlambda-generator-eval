import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
    payload = {
        "customer": {"name": "Ada"},
        "items": [
            {"sku": "A-1", "qty": 2},
            {"sku": "B-7", "qty": 1},
        ],
    }

    try:
        result = requests.post(url, json=payload, timeout=10)
        result.raise_for_status()
        body = result.json()["body"]
        return {
            "customer": body["customer"]["name"],
            "items": len(body["items"]),
        }
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, f"Echo request failed: {exc}")
