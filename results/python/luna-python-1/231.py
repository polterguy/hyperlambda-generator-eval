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
        payload["price"] = price

    result = requests.patch(URL, json=payload)
    result.raise_for_status()
    echoed = result.json()
    body = echoed.get("body", {})

    return {
        "count": len(body),
        "status": body.get("status"),
    }
