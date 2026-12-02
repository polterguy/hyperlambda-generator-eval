import requests
from runtime import HttpError


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
    try:
        result = requests.post(
            url,
            params={"page": 2},
            json={"a": 1},
            headers={"X-Echo": "trace-42", "Content-Type": "application/json"},
            timeout=10,
        )
    except requests.RequestException as exc:
        raise HttpError(502, f"Echo endpoint request failed: {exc}")

    if not result.ok:
        raise HttpError(502, "Echo endpoint returned an error")

    try:
        echoed = result.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint returned invalid JSON")

    body = echoed.get("body", {})
    return {
        "echo": echoed.get("x-echo"),
        "body": {
            "page": body.get("page"),
            "a": body.get("a"),
        },
    }
