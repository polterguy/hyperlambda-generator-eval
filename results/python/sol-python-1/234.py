import math

import requests
from runtime import HttpError


ECHO_URL = (
    "http://localhost:5000/magic/modules/"
    "fine-tune-hyperlambda/generator-eval/fixtures/echo"
)


def handle(args, request, response):
    qty = args.get("qty")
    active = args.get("active")
    price = args.get("price")

    if type(qty) is not int:
        raise HttpError(400, "qty is required and must be an integer.")
    if type(active) is not bool:
        raise HttpError(400, "active is required and must be a boolean.")
    if type(price) not in (int, float) or (
        type(price) is float and not math.isfinite(price)
    ):
        raise HttpError(400, "price is required and must be a finite number.")

    payload = {"qty": qty, "active": active, "price": price}
    try:
        reply = requests.patch(
            ECHO_URL, json=payload, timeout=10, allow_redirects=False
        )
        reply.raise_for_status()
        body = reply.json()["body"]
        return {key: body[key] for key in payload}
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "The echo endpoint did not return the expected response.") from exc
