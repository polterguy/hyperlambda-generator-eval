import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.post(
            "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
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
        body = echoed["body"]
        return {
            "echo": echoed.get("x-echo"),
            "body": {
                "page": body.get("page"),
                "a": body.get("a"),
            },
        }
    except requests.RequestException as exc:
        raise HttpError(502, "Echo endpoint request failed") from exc
    except (ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "Echo endpoint returned an invalid response") from exc
