import requests

from runtime import HttpError


ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    payload = {}
    for name in ("name", "email", "phone"):
        if name in args:
            if not isinstance(args[name], str):
                raise HttpError(400, f"{name} must be a string")
            payload[name] = args[name]

    try:
        result = requests.put(
            ECHO_URL, json=payload, timeout=10, allow_redirects=False
        )
        if not 200 <= result.status_code < 300:
            raise HttpError(502, "Echo endpoint returned an unsuccessful status")
        echoed = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "Could not read the echo endpoint response") from exc

    if not isinstance(echoed, dict) or not isinstance(echoed.get("body"), dict):
        raise HttpError(502, "Echo endpoint returned an invalid body")

    body = echoed["body"]
    return {"count": len(body), "email": body.get("email")}
