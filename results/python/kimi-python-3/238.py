import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
    resp = requests.post(
        url,
        headers={
            "X-Echo": "trace-42",
            "Content-Type": "application/json",
        },
        params={"page": 2},
        json={"a": 1},
    )
    try:
        data = resp.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return JSON")
    body = data.get("body") or {}
    return {
        "echo": data.get("x-echo"),
        "page": body.get("page"),
        "a": body.get("a"),
    }
