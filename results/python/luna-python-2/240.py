import requests
from runtime import HttpError


def handle(args, request, response):
    if "quantity" not in args:
        raise HttpError(400, "Missing required argument: quantity")

    quantity = args["quantity"]
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise HttpError(400, "quantity must be an integer")

    result = requests.post(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        json={"quantity": quantity},
        timeout=30,
    )

    if result.status_code != 200:
        try:
            error = result.json().get("error", "Request failed")
        except (ValueError, AttributeError):
            error = "Request failed"
        raise HttpError(400, str(error))

    return {"accepted": True}
