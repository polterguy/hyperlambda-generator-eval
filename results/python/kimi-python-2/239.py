import requests

from runtime import HttpError, path, virtual, db_path, log

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    payload = {
        "user": {
            "name": "Ada",
            "roles": ["admin", "developer"],
        }
    }

    try:
        upstream = requests.post(ECHO_URL, json=payload, timeout=30)
    except requests.RequestException as exc:
        log("error", "echo endpoint request failed", error=str(exc))
        raise HttpError(502, "Failed to reach the echo endpoint")

    try:
        echoed = upstream.json()
    except ValueError:
        log("error", "echo endpoint returned non-JSON", status=upstream.status_code)
        raise HttpError(502, "Echo endpoint returned an invalid response")

    try:
        second_role = echoed["body"]["user"]["roles"][1]
    except (KeyError, IndexError, TypeError):
        log("error", "echo response missing expected fields", echoed=echoed)
        raise HttpError(502, "Echo endpoint did not echo the expected payload")

    return second_role
