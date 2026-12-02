import requests
from runtime import HttpError, path, virtual, db_path, log

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    payload = {}
    for key in ("name", "email", "phone"):
        if key in args:
            payload[key] = args[key]

    try:
        upstream = requests.put(ECHO_URL, json=payload)
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to reach echo endpoint: {exc}")

    try:
        data = upstream.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return valid JSON")

    body = data.get("body") or {}

    return {
        "count": len(body),
        "email": body.get("email"),
    }
