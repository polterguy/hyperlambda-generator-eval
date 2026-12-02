import requests
from runtime import HttpError


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
    try:
        result = requests.post(
            url,
            headers={
                "X-Echo": "trace-42",
                "Content-Type": "application/json",
            },
            params={"page": 2},
            json={"a": 1},
            timeout=15,
        )
        result.raise_for_status()
        echoed = result.json()
    except requests.RequestException as exc:
        raise HttpError(502, "Echo endpoint request failed") from exc
    except ValueError as exc:
        raise HttpError(502, "Echo endpoint returned invalid JSON") from exc

    body = echoed.get("body", {})
    return {
        "echo": echoed.get("x-echo"),
        "body": {
            "page": body.get("page"),
            "a": body.get("a"),
        },
    }
