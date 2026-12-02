import requests

from runtime import HttpError

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    payload = {
        "user": {
            "name": "Ada",
            "roles": ["admin", "developer"],
        }
    }

    try:
        result = requests.post(ECHO_URL, json=payload, timeout=30)
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to reach echo endpoint: {exc}")

    if result.status_code != 200:
        raise HttpError(502, f"Echo endpoint responded with status {result.status_code}")

    try:
        echoed = result.json()
        return echoed["body"]["user"]["roles"][1]
    except (ValueError, KeyError, IndexError, TypeError):
        raise HttpError(502, "Echo endpoint returned an unexpected response")
