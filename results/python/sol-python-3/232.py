import requests

from runtime import HttpError


ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    identifier = args.get("id")
    if type(identifier) is not int or not -(2**63) <= identifier < 2**63:
        raise HttpError(400, "id is required and must be a signed 64-bit integer")

    try:
        result = requests.delete(
            ECHO_URL,
            params={"id": identifier},
            timeout=10,
            allow_redirects=False,
        )
        if not 200 <= result.status_code < 300:
            raise HttpError(502, "Echo endpoint returned an unsuccessful status")
        echoed = result.json()
        return {"verb": echoed["verb"], "id": echoed["body"]["id"]}
    except requests.Timeout as exc:
        raise HttpError(504, "Echo endpoint timed out") from exc
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "Could not read a valid response from the echo endpoint") from exc
