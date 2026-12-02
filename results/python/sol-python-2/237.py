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
            raise HttpError(400, f"{key} is required and must be a string")
        form[key] = value

    try:
        result = requests.post(
            ECHO_URL, data=form, timeout=10, allow_redirects=False
        )
        result.raise_for_status()
        body = result.json()["body"]
        return {"name": body["name"], "city": body["city"]}
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "The echo endpoint did not return a valid response") from exc
