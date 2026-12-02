import requests

from runtime import HttpError


ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    for key in ("token", "name"):
        if not isinstance(args.get(key), str):
            raise HttpError(400, f"{key} is required and must be a string")

    try:
        result = requests.put(
            ECHO_URL,
            json={"name": args["name"]},
            headers={"Authorization": f"Bearer {args['token']}"},
            timeout=10,
            allow_redirects=False,
        )
    except (requests.exceptions.InvalidHeader, UnicodeEncodeError):
        raise HttpError(400, "token cannot be used in an Authorization header") from None
    except requests.exceptions.Timeout:
        raise HttpError(504, "The echo endpoint timed out") from None
    except requests.exceptions.RequestException:
        raise HttpError(502, "Could not reach the echo endpoint") from None

    if not 200 <= result.status_code < 300:
        raise HttpError(502, "The echo endpoint returned an unsuccessful status")

    try:
        payload = result.json()
    except ValueError:
        raise HttpError(502, "The echo endpoint returned invalid JSON") from None

    if not isinstance(payload, dict) or not isinstance(payload.get("authorization"), str):
        raise HttpError(502, "The echo endpoint did not return an Authorization header")

    return {"authorization": payload["authorization"]}
