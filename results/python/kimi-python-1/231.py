import decimal

import requests

from runtime import HttpError, path, virtual, db_path, log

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
        if isinstance(price, bool):
            raise HttpError(400, "Argument 'price' must be a decimal number.")
        try:
            price = float(decimal.Decimal(str(price)))
        except (decimal.InvalidOperation, ValueError, TypeError):
            raise HttpError(400, "Argument 'price' must be a decimal number.")
        payload["price"] = price

    try:
        upstream = requests.patch(ECHO_URL, json=payload, timeout=30)
    except requests.RequestException:
        raise HttpError(502, "Could not reach the echo endpoint.")

    if upstream.status_code >= 400:
        raise HttpError(502, "The echo endpoint returned an error.")

    try:
        echoed = upstream.json()
    except ValueError:
        raise HttpError(502, "The echo endpoint did not return valid JSON.")

    body = echoed.get("body")
    if not isinstance(body, dict):
        body = {}

    return {
        "count": len(body),
        "status": body.get("status"),
    }
