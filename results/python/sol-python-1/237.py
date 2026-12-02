import requests

from runtime import HttpError


ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    form = {}
    for field in ("name", "city"):
        value = args.get(field)
        if not isinstance(value, str):
            raise HttpError(400, f"{field} is required and must be a string")
        form[field] = value

    try:
        result = requests.post(
            ECHO_URL,
            data=form,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
            allow_redirects=False,
        )
    except requests.RequestException:
        raise HttpError(502, "Could not reach the echo endpoint") from None

    if not 200 <= result.status_code < 300:
        raise HttpError(502, "The echo endpoint returned an unsuccessful status")

    try:
        body = result.json()["body"]
        echoed = {field: body[field] for field in form}
    except (ValueError, KeyError, TypeError):
        raise HttpError(502, "The echo endpoint returned an invalid response") from None

    if not all(isinstance(value, str) for value in echoed.values()):
        raise HttpError(502, "The echo endpoint returned invalid form values")

    return echoed
