import requests

from runtime import HttpError, path, virtual, db_path, log

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    # Validate the three mandatory arguments.
    for name in ("qty", "active", "price"):
        if name not in args:
            raise HttpError(400, f"Missing mandatory argument '{name}'.")

    qty = args["qty"]
    active = args["active"]
    price = args["price"]

    if isinstance(qty, bool) or not isinstance(qty, int):
        raise HttpError(400, "Argument 'qty' must be an int.")
    if not isinstance(active, bool):
        raise HttpError(400, "Argument 'active' must be a bool.")
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        raise HttpError(400, "Argument 'price' must be a decimal.")

    payload = {"qty": qty, "active": active, "price": price}

    # Send the three values as a JSON payload via HTTP PATCH.
    try:
        result = requests.patch(ECHO_URL, json=payload, timeout=30)
    except requests.RequestException as exc:
        raise HttpError(502, f"Could not reach the echo endpoint: {exc}")

    if result.status_code != 200:
        raise HttpError(502, f"Echo endpoint responded with HTTP {result.status_code}.")

    try:
        echoed = result.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return a JSON response.")

    body = echoed.get("body")
    if not isinstance(body, dict):
        raise HttpError(502, "Echo endpoint response is missing the [body] object.")

    # Return the three values the endpoint echoed back under [body].
    return {
        "qty": body.get("qty"),
        "active": body.get("active"),
        "price": body.get("price"),
    }
