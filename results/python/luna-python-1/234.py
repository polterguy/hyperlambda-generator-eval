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
    raw_price = args["price"]

    if isinstance(qty, bool) or not isinstance(qty, int):
        raise HttpError(400, "Argument 'qty' must be an integer")
    if not isinstance(active, bool):
        raise HttpError(400, "Argument 'active' must be a boolean")
    if isinstance(raw_price, bool) or not isinstance(raw_price, (int, float, str)):
        raise HttpError(400, "Argument 'price' must be a decimal")

    try:
        price = Decimal(str(raw_price))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Argument 'price' must be a decimal")

    if not price.is_finite():
        raise HttpError(400, "Argument 'price' must be a finite decimal")

    # Encode Decimal as a JSON number rather than a quoted string or rounded float.
    marker = "__decimal_price_value__"
    payload = json.dumps(
        {"qty": qty, "active": active, "price": marker},
        separators=(",", ":"),
    )
    payload = payload.replace(
        json.dumps(marker),
        format(price, "f"),
    )

    try:
        result = requests.patch(
            URL,
            data=payload,
            headers={"Content-Type": "application/json"},
            timeout=30,
        )
    except requests.RequestException as exc:
        raise HttpError(502, f"Echo request failed: {exc}")

    if not result.ok:
        raise HttpError(502, f"Echo endpoint returned HTTP {result.status_code}")

    try:
        echoed = result.json()["body"]
        return {
            "qty": echoed["qty"],
            "active": echoed["active"],
            "price": echoed["price"],
        }
    except (ValueError, KeyError, TypeError):
        raise HttpError(502, "Echo endpoint returned an invalid response")
