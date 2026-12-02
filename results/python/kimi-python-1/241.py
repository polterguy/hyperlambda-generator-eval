import requests

URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    # Forward only the arguments the caller actually supplied.
    payload = {}
    for key in ("name", "email", "phone"):
        if key in args:
            payload[key] = args[key]

    resp = requests.put(URL, json=payload)
    data = resp.json()

    body = data.get("body") or {}
    return {
        "count": len(body),
        "email": body.get("email"),
    }
