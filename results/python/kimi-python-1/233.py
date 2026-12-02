import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    token = args.get("token")
    if not isinstance(token, str) or not token:
        raise HttpError(400, "Missing or invalid mandatory argument: token")

    name = args.get("name")
    if not isinstance(name, str) or not name:
        raise HttpError(400, "Missing or invalid mandatory argument: name")

    echo_response = requests.put(
        ECHO_URL,
        json={"name": name},
        headers={"Authorization": f"Bearer {token}"},
    )

    try:
        echoed = echo_response.json()
    except ValueError:
        log(
            "error",
            "Echo endpoint did not return JSON",
            status=echo_response.status_code,
        )
        raise HttpError(502, "Echo endpoint returned an invalid response")

    return {"authorization": echoed.get("authorization")}
