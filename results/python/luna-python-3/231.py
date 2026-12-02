import math

import requests
from runtime import HttpError


URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    payload = {}

    if "status" in args:
        if not isinstance(args["status"], str):
            raise HttpError(400, "status must be a string")
        payload["status"] = args["status"]

    if "price" in args:
        price = args["price"]
        if isinstance(price, bool) or not isinstance(price, (int, float)):
            raise HttpError(400, "price must be a decimal")
        if isinstance(price, float) and not math.isfinite(price):
            raise HttpError(400, "price must be a finite decimal")
        payload["price"] = price

    try:
        result = requests.patch(URL, json=payload, timeout=10)
    except requests.RequestException:
        raise HttpError(502, "Could not reach the echo endpoint")

    if not result.ok:
        raise HttpError(502, "The echo endpoint returned an error")

    try:
        echoed = result.json()
        body = echoed["body"]
    except (ValueError, KeyError, TypeError):
        raise HttpError(502, "The echo endpoint returned an invalid response")

    if not isinstance(body, dict):
        raise HttpError(502, "The echo endpoint returned an invalid body")

    return {"count": len(body), "status": body.get("status")}
