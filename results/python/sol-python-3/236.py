import requests
from runtime import HttpError


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
    payload = {
        "customer": {"name": "Ada"},
        "items": [{"sku": "A-1", "qty": 2}, {"sku": "B-7", "qty": 1}],
    }

    try:
        upstream = requests.post(url, json=payload, timeout=10, allow_redirects=False)
        if not 200 <= upstream.status_code < 300:
            raise HttpError(502, "The echo endpoint returned an unexpected status.")
        body = upstream.json()["body"]
        name = body["customer"]["name"]
        items = body["items"]
        if not isinstance(name, str) or not isinstance(items, list):
            raise ValueError("Unexpected echo response")
    except requests.Timeout as exc:
        raise HttpError(504, "The echo endpoint timed out.") from exc
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "The echo endpoint failed or returned an invalid response.") from exc

    return {"customer": name, "items": len(items)}
