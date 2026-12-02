import requests

from runtime import HttpError


ECHO_URL = (
    "http://localhost:5000/magic/modules/"
    "fine-tune-hyperlambda/generator-eval/fixtures/echo"
)


def handle(args, request, response):
    payload = {}
    for field in ("name", "email", "phone"):
        if field in args:
            if not isinstance(args[field], str):
                raise HttpError(400, f"{field} must be a string")
            payload[field] = args[field]

    try:
        result = requests.put(
            ECHO_URL, json=payload, timeout=10, allow_redirects=False
        )
        result.raise_for_status()
        echoed = result.json()
    except (requests.RequestException, ValueError) as exc:
        raise HttpError(502, "The echo endpoint did not return a valid response") from exc

    if not isinstance(echoed, dict) or not isinstance(echoed.get("body"), dict):
        raise HttpError(502, "The echo endpoint did not return a JSON object in body")

    body = echoed["body"]
    return {"count": len(body), "email": body.get("email")}
