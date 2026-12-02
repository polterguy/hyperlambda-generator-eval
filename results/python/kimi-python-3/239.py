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
        log("error", "Failed to reach echo endpoint", error=str(exc))
        raise HttpError(502, f"Failed to reach echo endpoint: {exc}")

    if result.status_code != 200:
        raise HttpError(502, f"Echo endpoint returned status {result.status_code}")

    try:
        data = result.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return valid JSON")

    try:
        second_role = data["body"]["user"]["roles"][1]
    except (KeyError, IndexError, TypeError):
        raise HttpError(502, "Echo endpoint response did not contain the expected second role")

    return second_role
