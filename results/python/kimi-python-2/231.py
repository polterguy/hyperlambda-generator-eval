"""PATCHes the caller-supplied optional arguments to the echo fixture and
reports how many fields were echoed back, plus the echoed status."""

import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    payload = {}

    if "status" in args:
        status = args["status"]
        if not isinstance(status, str):
            raise HttpError(400, "Argument 'status' must be a string.")
        payload["status"] = status

    if "price" in args:
        price = args["price"]
        if isinstance(price, bool) or not isinstance(price, (int, float)):
            raise HttpError(400, "Argument 'price' must be a decimal.")
        payload["price"] = price

    try:
        echo_response = requests.patch(ECHO_URL, json=payload, timeout=30)
    except requests.RequestException as exc:
        raise HttpError(502, f"Echo endpoint unreachable: {exc}")

    if echo_response.status_code != 200:
        raise HttpError(
            502,
            f"Echo endpoint responded with status {echo_response.status_code}.",
        )

    try:
        echoed = echo_response.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return JSON.")

    body = echoed.get("body")
    if not isinstance(body, dict):
        body = {}

    return {
        "count": len(body),
        "status": body.get("status"),
    }
