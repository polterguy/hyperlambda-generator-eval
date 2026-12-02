import requests

from runtime import HttpError, path, virtual, db_path, log

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    # Build the payload holding only the arguments the caller supplied.
    payload = {}

    if "status" in args:
        status = args["status"]
        if status is not None and not isinstance(status, str):
            raise HttpError(400, "status must be a string")
        payload["status"] = status

    if "price" in args:
        price = args["price"]
        if price is not None and (
            isinstance(price, bool) or not isinstance(price, (int, float))
        ):
            raise HttpError(400, "price must be a decimal")
        payload["price"] = price

    # Send the PATCH request with the JSON payload.
    result = requests.patch(ECHO_URL, json=payload)

    if not result.ok:
        raise HttpError(result.status_code, "echo endpoint request failed")

    echoed = result.json()
    body = echoed.get("body") or {}

    return {
        "count": len(body),
        "status": body.get("status"),
    }
