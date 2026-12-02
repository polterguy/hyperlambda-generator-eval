import requests
from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    payload = {}
    for field in ("name", "email", "phone"):
        if field in args:
            value = args[field]
            if not isinstance(value, str):
                raise HttpError(400, f"{field} must be a string")
            payload[field] = value

    try:
        echoed = requests.put(
            ECHO_URL, json=payload, timeout=10, allow_redirects=False
        )
        if not 200 <= echoed.status_code < 300:
            raise HttpError(502, "The echo endpoint returned an unexpected status")
        result = echoed.json()
    except requests.RequestException as exc:
        raise HttpError(502, "The echo endpoint did not return a valid response") from exc

    if not isinstance(result, dict) or not isinstance(result.get("body"), dict):
        raise HttpError(502, "The echo response is missing a valid body")

    body = result["body"]
    return {"count": len(body), "email": body.get("email")}
