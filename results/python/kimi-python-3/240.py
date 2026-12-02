import requests

from runtime import HttpError


def handle(args, request, response):
    quantity = args.get("quantity")
    if quantity is None or isinstance(quantity, bool) or not isinstance(quantity, int):
        raise HttpError(400, "Missing or invalid mandatory argument: quantity")

    resp = requests.post(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        json=quantity,
    )

    if resp.status_code != 200:
        message = None
        try:
            body = resp.json()
            if isinstance(body, dict):
                message = body.get("error")
        except ValueError:
            message = None
        if not message:
            message = resp.text or "Endpoint request failed"
        raise HttpError(400, message)

    return {"accepted": True}
