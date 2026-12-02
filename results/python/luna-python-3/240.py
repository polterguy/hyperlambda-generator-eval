import requests
from runtime import HttpError


def handle(args, request, response):
    quantity = args.get("quantity")
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise HttpError(400, "quantity must be an integer")

    result = requests.post(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        json={"quantity": quantity},
    )

    if result.status_code != 200:
        try:
            error = result.json().get("error")
        except (ValueError, AttributeError):
            error = None
        raise HttpError(400, str(error) if error is not None else result.text)

    return {"accepted": True}
