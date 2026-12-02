import json
from decimal import Decimal, InvalidOperation

import requests

from runtime import HttpError


URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    for name in ("qty", "active", "price"):
        if name not in args:
            raise HttpError(400, f"Missing required argument: {name}")

    qty = args["qty"]
    active = args["active"]
    price_value = args["price"]

    if isinstance(qty, bool) or not isinstance(qty, int):
        raise HttpError(400, "Argument 'qty' must be an integer")
    if not isinstance(active, bool):
        raise HttpError(400, "Argument 'active' must be a boolean")
    if isinstance(price_value, bool) or not isinstance(price_value, (int, float)):
        raise HttpError(400, "Argument 'price' must be a decimal number")

    try:
        price = Decimal(str(price_value))
        if not price.is_finite():
            raise ValueError
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Argument 'price' must be a finite decimal number")

    payload = (
        '{"qty":'
        + json.dumps(qty)
        + ',"active":'
        + json.dumps(active)
        + ',"price":'
        + format(price, "f")
        + "}"
    )

    try:
        upstream = requests.patch(
            URL,
            data=payload,
            headers={"Content-Type": "application/json"},
            timeout=30,
        )
    except requests.RequestException:
        raise HttpError(502, "The echo endpoint could not be reached")

    if not upstream.ok:
        raise HttpError(502, "The echo endpoint returned an error")

    try:
        echoed = upstream.json()["body"]
        return {
            "qty": echoed["qty"],
            "active": echoed["active"],
            "price": echoed["price"],
        }
    except (ValueError, KeyError, TypeError):
        raise HttpError(502, "The echo endpoint returned an invalid response")
