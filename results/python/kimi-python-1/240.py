import requests

from runtime import HttpError, path, virtual, db_path, log

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    quantity = args.get("quantity")
    if quantity is None or isinstance(quantity, bool) or not isinstance(quantity, int):
        raise HttpError(400, "Missing or invalid mandatory argument: quantity")

    endpoint_response = requests.post(ECHO_URL, json={"quantity": quantity})

    if endpoint_response.status_code != 200:
        try:
            error_message = endpoint_response.json().get("error")
        except ValueError:
            error_message = None
        raise HttpError(400, error_message or "The endpoint rejected the request")

    return {"accepted": True}
