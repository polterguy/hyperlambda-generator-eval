from runtime import HttpError
import requests


def handle(args, request, response):
    token = args.get("token")
    if not isinstance(token, str) or not token:
        raise HttpError(400, "Argument 'token' is mandatory and must be a string.")

    name = args.get("name")
    if not isinstance(name, str) or not name:
        raise HttpError(400, "Argument 'name' is mandatory and must be a string.")

    url = (
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
        "generator-eval/fixtures/echo"
    )

    try:
        result = requests.put(
            url,
            json={"name": name},
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
    except requests.RequestException as exc:
        log("error", "Echo endpoint request failed", error=str(exc))
        raise HttpError(502, "Could not reach the echo endpoint.")

    try:
        echoed = result.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return valid JSON.")

    return {"authorization": echoed.get("authorization")}
