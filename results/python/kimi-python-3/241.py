import requests

from runtime import HttpError, path, virtual, db_path, log

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
ALLOWED_FIELDS = ("name", "email", "phone")


def handle(args, request, response):
    # Collect only the arguments the caller actually supplied.
    payload = {}
    for field in ALLOWED_FIELDS:
        if field in args:
            value = args[field]
            if not isinstance(value, str):
                raise HttpError(400, f"Argument '{field}' must be a string")
            payload[field] = value

    # Forward the supplied arguments as a JSON payload via HTTP PUT.
    try:
        result = requests.put(ECHO_URL, json=payload, timeout=30)
    except requests.RequestException as exc:
        log("error", "Echo endpoint request failed", error=str(exc))
        raise HttpError(502, "Failed to reach the echo endpoint")

    try:
        echoed = result.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return valid JSON")

    body = echoed.get("body") or {}

    return {
        "count": len(body),
        "email": body.get("email"),
    }
