import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    quantity = args.get("quantity")
    if type(quantity) is not int:
        raise HttpError(400, "quantity is required and must be an integer")

    try:
        result = requests.post(
            ECHO_URL,
            json={"quantity": quantity},
            timeout=10,
            allow_redirects=False,
        )
    except requests.RequestException as exc:
        raise HttpError(502, "Could not reach the echo endpoint") from exc

    if result.status_code != 200:
        try:
            payload = result.json()
        except ValueError:
            payload = None
        message = payload.get("error") if isinstance(payload, dict) else None
        if not isinstance(message, str):
            message = "The echo endpoint returned an error"
        raise HttpError(400, message)

    return {"accepted": True}
