import math

import requests
from runtime import HttpError, path, virtual, db_path, log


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
    price = args["price"]

    if isinstance(qty, bool) or not isinstance(qty, int):
        raise HttpError(400, "Argument 'qty' must be an integer")
    if not isinstance(active, bool):
        raise HttpError(400, "Argument 'active' must be a boolean")
    if (
        isinstance(price, bool)
        or not isinstance(price, (int, float))
        or not math.isfinite(price)
    ):
        raise HttpError(400, "Argument 'price' must be a finite decimal")

    try:
        result = requests.patch(
            URL,
            json={"qty": qty, "active": active, "price": price},
            timeout=30,
        )
        result.raise_for_status()
        echoed = result.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Echo endpoint request failed") from exc
    except ValueError as exc:
        raise HttpError(502, "Echo endpoint returned invalid JSON") from exc

    body = echoed.get("body") if isinstance(echoed, dict) else None
    if not isinstance(body, dict) or any(
        name not in body for name in ("qty", "active", "price")
    ):
        raise HttpError(502, "Echo endpoint returned an invalid response")

    return {
        "qty": body["qty"],
        "active": body["active"],
        "price": body["price"],
    }
