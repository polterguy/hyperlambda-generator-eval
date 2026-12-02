import requests

from runtime import HttpError


def handle(args, request, response):
    payload = {}
    for name in ("name", "email", "phone"):
        if name in args:
            if not isinstance(args[name], str):
                raise HttpError(400, f"{name} must be a string")
            payload[name] = args[name]

    upstream = requests.put(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        json=payload,
        timeout=30,
    )
    upstream.raise_for_status()

    echoed = upstream.json()
    body = echoed.get("body", {})
    return {
        "count": len(body),
        "email": body.get("email"),
    }
