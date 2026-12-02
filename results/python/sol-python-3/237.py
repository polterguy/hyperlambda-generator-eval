import requests
from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    form = {}
    for key in ("name", "city"):
        value = args.get(key)
        if not isinstance(value, str):
            raise HttpError(400, f"{key} is required and must be a string.")
        form[key] = value

    try:
        with requests.post(
            ECHO_URL,
            data=form,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
            allow_redirects=False,
        ) as upstream:
            if not 200 <= upstream.status_code < 300:
                raise HttpError(502, "The echo endpoint returned an unsuccessful status.")
            payload = upstream.json()
    except requests.RequestException:
        raise HttpError(502, "Could not get a valid response from the echo endpoint.") from None

    body = payload.get("body") if isinstance(payload, dict) else None
    if not isinstance(body, dict) or any(
        not isinstance(body.get(key), str) for key in form
    ):
        raise HttpError(502, "The echo endpoint did not return name and city.")

    return {key: body[key] for key in form}
