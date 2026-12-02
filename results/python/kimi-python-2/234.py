from decimal import Decimal, InvalidOperation

import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def _require(args, name):
    if not isinstance(args, dict) or name not in args or args[name] is None:
        raise HttpError(400, f"Missing mandatory argument '{name}'")
    return args[name]


def handle(args, request, response):
    # Validate mandatory "qty" (int; bools are not accepted as ints).
    qty = _require(args, "qty")
    if isinstance(qty, bool) or not isinstance(qty, int):
        raise HttpError(400, "Argument 'qty' must be an int")

    # Validate mandatory "active" (bool).
    active = _require(args, "active")
    if not isinstance(active, bool):
        raise HttpError(400, "Argument 'active' must be a bool")

    # Validate mandatory "price" (decimal).
    price = _require(args, "price")
    if isinstance(price, bool) or not isinstance(price, (int, float, str)):
        raise HttpError(400, "Argument 'price' must be a decimal")
    try:
        price_decimal = Decimal(str(price))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Argument 'price' must be a decimal")

    payload = {
        "qty": qty,
        "active": active,
        "price": float(price_decimal),
    }

    try:
        echoed = requests.patch(ECHO_URL, json=payload, timeout=30)
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not reach echo endpoint: {exc}")

    if not (200 <= echoed.status_code < 300):
        raise HttpError(502, f"Echo endpoint responded with HTTP {echoed.status_code}")

    try:
        body = echoed.json().get("body")
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return JSON")

    if not isinstance(body, dict):
        raise HttpError(502, "Echo endpoint response is missing 'body'")

    return {
        "qty": body.get("qty"),
        "active": body.get("active"),
        "price": body.get("price"),
    }
