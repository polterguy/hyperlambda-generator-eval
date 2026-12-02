from decimal import Decimal, InvalidOperation

import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda"
    "/generator-eval/fixtures/echo"
)


def handle(args, request, response):
    if "qty" not in args:
        raise HttpError(400, "Missing mandatory argument 'qty'.")
    qty = args["qty"]
    if isinstance(qty, bool) or not isinstance(qty, int):
        raise HttpError(400, "Argument 'qty' must be an int.")

    if "active" not in args:
        raise HttpError(400, "Missing mandatory argument 'active'.")
    active = args["active"]
    if not isinstance(active, bool):
        raise HttpError(400, "Argument 'active' must be a bool.")

    if "price" not in args:
        raise HttpError(400, "Missing mandatory argument 'price'.")
    price = args["price"]
    if isinstance(price, bool) or not isinstance(price, (int, float, str)):
        raise HttpError(400, "Argument 'price' must be a decimal.")
    try:
        Decimal(str(price))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Argument 'price' must be a decimal.")

    payload = {"qty": qty, "active": active, "price": price}

    try:
        upstream = requests.patch(ECHO_URL, json=payload, timeout=30)
    except requests.RequestException as exc:
        raise HttpError(502, f"Echo endpoint unreachable: {exc}")

    try:
        echoed = upstream.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return JSON.")

    body = echoed.get("body") or {}

    return {
        "qty": body.get("qty"),
        "active": body.get("active"),
        "price": body.get("price"),
    }
