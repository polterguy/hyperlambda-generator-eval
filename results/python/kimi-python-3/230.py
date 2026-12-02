from runtime import HttpError, path, virtual, db_path, log

import requests

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    # Validate mandatory "string" argument [name].
    if "name" not in args or not isinstance(args["name"], str):
        raise HttpError(400, "Missing or invalid mandatory argument 'name': expected a string.")
    name = args["name"]

    # Validate mandatory "decimal" argument [price].
    if (
        "price" not in args
        or isinstance(args["price"], bool)
        or not isinstance(args["price"], (int, float))
    ):
        raise HttpError(400, "Missing or invalid mandatory argument 'price': expected a decimal.")
    price = args["price"]

    # Send both as a JSON payload in an HTTP PUT request to the echo endpoint.
    echoed = requests.put(ECHO_URL, json={"name": name, "price": price})
    echoed.raise_for_status()
    payload = echoed.json()

    # Return the [name] and [price] the endpoint echoed back under [body].
    body = payload.get("body") or {}
    return {
        "name": body.get("name"),
        "price": body.get("price"),
    }
