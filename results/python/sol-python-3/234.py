import json
from decimal import Decimal, InvalidOperation

import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    qty = args.get("qty")
    active = args.get("active")
    raw_price = args.get("price")

    if type(qty) is not int:
        raise HttpError(400, "qty must be an integer")
    if type(active) is not bool:
        raise HttpError(400, "active must be a boolean")
    if type(raw_price) not in (int, float, str, Decimal):
        raise HttpError(400, "price must be a finite decimal")
    try:
        price = Decimal(str(raw_price))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "price must be a finite decimal") from None
    if not price.is_finite():
        raise HttpError(400, "price must be a finite decimal")

    # Encode the decimal as a JSON number without converting it to a float.
    payload = (
        '{"qty":' + json.dumps(qty)
        + ',"active":' + json.dumps(active)
        + ',"price":' + str(price) + "}"
    )
    try:
        upstream = requests.patch(
            ECHO_URL,
            data=payload.encode("ascii"),
            headers={"Content-Type": "application/json"},
            timeout=10,
            allow_redirects=False,
        )
    except requests.Timeout:
        raise HttpError(504, "The echo endpoint timed out") from None
    except requests.RequestException:
        raise HttpError(502, "Could not reach the echo endpoint") from None

    if not 200 <= upstream.status_code < 300:
        raise HttpError(502, "The echo endpoint returned an unsuccessful status")
    try:
        body = upstream.json()["body"]
        return {key: body[key] for key in ("qty", "active", "price")}
    except (ValueError, KeyError, TypeError):
        raise HttpError(502, "The echo endpoint returned an invalid response") from None
