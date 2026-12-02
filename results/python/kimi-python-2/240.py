import requests

from runtime import HttpError, path, virtual, db_path, log

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    if "quantity" not in args:
        raise HttpError(400, "Missing mandatory argument: 'quantity'")

    quantity = args["quantity"]
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise HttpError(400, "Argument 'quantity' must be an integer")

    try:
        resp = requests.post(ECHO_URL, json={"quantity": quantity})
    except requests.RequestException as exc:
        log("error", "Echo endpoint request failed", error=str(exc))
        raise HttpError(400, f"Echo endpoint request failed: {exc}")

    if resp.status_code != 200:
        message = None
        try:
            data = resp.json()
            if isinstance(data, dict):
                message = data.get("error")
        except ValueError:
            pass
        if not message:
            message = resp.text or f"Echo endpoint returned status {resp.status_code}"
        raise HttpError(400, message)

    return {"accepted": True}
