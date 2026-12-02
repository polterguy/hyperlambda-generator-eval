import math

import requests

from runtime import HttpError


ECHO_URL = (
    "http://localhost:5000/magic/modules/"
    "fine-tune-hyperlambda/generator-eval/fixtures/echo"
)


def handle(args, request, response):
    payload = {}

    if "status" in args:
        status = args["status"]
        if not isinstance(status, str):
            raise HttpError(400, "status must be a string")
        payload["status"] = status

    if "price" in args:
        price = args["price"]
        if type(price) not in (int, float) or (
            isinstance(price, float) and not math.isfinite(price)
        ):
            raise HttpError(400, "price must be a finite JSON number")
        payload["price"] = price

    try:
        upstream = requests.patch(
            ECHO_URL, json=payload, timeout=10, allow_redirects=False
        )
        if not 200 <= upstream.status_code < 300:
            raise HttpError(502, "The echo endpoint returned an unsuccessful response")
        echoed = upstream.json()
    except requests.Timeout as exc:
        raise HttpError(504, "The echo endpoint timed out") from exc
    except requests.RequestException as exc:
        raise HttpError(502, "Could not obtain a valid response from the echo endpoint") from exc

    if not isinstance(echoed, dict) or not isinstance(echoed.get("body"), dict):
        raise HttpError(502, "The echo endpoint did not return a body object")

    body = echoed["body"]
    return {"count": len(body), "status": body.get("status")}
