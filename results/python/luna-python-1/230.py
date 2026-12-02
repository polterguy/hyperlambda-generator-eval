from decimal import Decimal, InvalidOperation
import math

import requests

from runtime import HttpError


URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    if "name" not in args or not isinstance(args["name"], str):
        raise HttpError(400, '"name" is required and must be a string')

    if "price" not in args:
        raise HttpError(400, '"price" is required')

    raw_price = args["price"]
    if isinstance(raw_price, bool):
        raise HttpError(400, '"price" must be a decimal')

    try:
        price_decimal = Decimal(str(raw_price))
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, '"price" must be a decimal')

    if not price_decimal.is_finite():
        raise HttpError(400, '"price" must be a finite decimal')

    if isinstance(raw_price, int):
        price = raw_price
    else:
        price = float(price_decimal)
        if not math.isfinite(price):
            raise HttpError(400, '"price" is out of range')

    try:
        result = requests.put(
            URL,
            json={"name": args["name"], "price": price},
            timeout=30,
        )
    except requests.RequestException:
        raise HttpError(502, "Could not reach the echo endpoint")

    if not result.ok:
        raise HttpError(502, "The echo endpoint returned an error")

    try:
        echoed = result.json()["body"]
        return {"name": echoed["name"], "price": echoed["price"]}
    except (ValueError, KeyError, TypeError):
        raise HttpError(502, "The echo endpoint returned an invalid response")
