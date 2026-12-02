from decimal import Decimal

import requests

from runtime import HttpError


ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    qty = args.get("qty")
    active = args.get("active")
    price = args.get("price")

    if type(qty) is not int:
        raise HttpError(400, "qty is required and must be an integer")
    if type(active) is not bool:
        raise HttpError(400, "active is required and must be a boolean")
    if type(price) not in (int, float, Decimal):
        raise HttpError(400, "price is required and must be a decimal number")

    price = Decimal(str(price))
    if not price.is_finite():
        raise HttpError(400, "price must be finite")

    active_json = "true" if active else "false"
    payload = f'{{"qty":{qty},"active":{active_json},"price":{price}}}'

    try:
        echoed = requests.patch(
            ECHO_URL,
            data=payload.encode("ascii"),
            headers={"Content-Type": "application/json"},
            timeout=10,
            allow_redirects=False,
        )
        echoed.raise_for_status()
        if not 200 <= echoed.status_code < 300:
            raise HttpError(502, "Unexpected response from the echo endpoint")
        body = echoed.json()["body"]
        return {key: body[key] for key in ("qty", "active", "price")}
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "Could not read the echo endpoint response") from exc
