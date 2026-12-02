import requests
from runtime import HttpError, log


def handle(args, request, response):
    url = (
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
        "generator-eval/fixtures/echo"
    )
    try:
        resp = requests.post(
            url,
            params={"page": 2},
            json={"a": 1},
            headers={
                "X-Echo": "trace-42",
                "Content-Type": "application/json",
            },
            timeout=30,
        )
    except requests.RequestException as exc:
        log("error", "echo endpoint request failed", error=str(exc))
        raise HttpError(502, f"Failed to reach echo endpoint: {exc}")

    if resp.status_code != 200:
        raise HttpError(502, f"Echo endpoint returned status {resp.status_code}")

    try:
        data = resp.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return valid JSON")

    body = data.get("body") or {}
    echo = resp.headers.get("X-Echo")
    if echo is None:
        echo = data.get("x-echo")

    return {
        "echo": echo,
        "page": body.get("page"),
        "a": body.get("a"),
    }
