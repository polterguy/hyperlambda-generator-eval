import requests

from runtime import HttpError, path, virtual, db_path, log

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    try:
        r = requests.post(
            ECHO_URL,
            headers={
                "X-Echo": "trace-42",
                "Content-Type": "application/json",
            },
            params={"page": 2},
            json={"a": 1},
            timeout=30,
        )
        r.raise_for_status()
    except requests.RequestException as exc:
        log("error", "echo request failed", error=str(exc))
        raise HttpError(502, f"echo endpoint request failed: {exc}")

    data = r.json()
    body = data.get("body", {})

    return {
        "echo": data.get("x-echo"),
        "page": body.get("page"),
        "a": body.get("a"),
    }
