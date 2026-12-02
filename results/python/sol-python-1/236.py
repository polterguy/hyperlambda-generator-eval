import requests

from runtime import HttpError


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
    payload = {
        "customer": {"name": "Ada"},
        "items": [{"sku": "A-1", "qty": 2}, {"sku": "B-7", "qty": 1}],
    }

    try:
        with requests.Session() as session:
            session.trust_env = False
            echoed = session.post(url, json=payload, timeout=10, allow_redirects=False)
            if not 200 <= echoed.status_code < 300:
                raise HttpError(502, "The echo endpoint returned an unsuccessful status.")
            body = echoed.json()["body"]
            name = body["customer"]["name"]
            items = body["items"]
    except requests.Timeout as exc:
        raise HttpError(504, "The echo endpoint timed out.") from exc
    except (requests.RequestException, KeyError, TypeError, ValueError) as exc:
        raise HttpError(502, "Could not read the echo endpoint response.") from exc

    if not isinstance(name, str) or not isinstance(items, list):
        raise HttpError(502, "The echo endpoint returned an invalid response.")

    return {"customer": name, "items": len(items)}
