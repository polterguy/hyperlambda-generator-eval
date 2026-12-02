import requests

from runtime import HttpError


ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda"
    "/generator-eval/fixtures/echo"
)


def handle(args, request, response):
    identifier = args.get("id")
    if type(identifier) is not int or not -(2**63) <= identifier < 2**63:
        raise HttpError(400, "id must be a signed 64-bit integer")

    try:
        with requests.delete(
            ECHO_URL,
            params={"id": identifier},
            timeout=10,
            allow_redirects=False,
        ) as upstream:
            if not 200 <= upstream.status_code < 300:
                raise HttpError(502, "The echo endpoint returned an unsuccessful status")
            echoed = upstream.json()
        return {"verb": echoed["verb"], "id": echoed["body"]["id"]}
    except requests.Timeout as exc:
        raise HttpError(504, "The echo endpoint timed out") from exc
    except requests.RequestException as exc:
        raise HttpError(502, "The echo endpoint request failed or returned invalid JSON") from exc
    except (KeyError, TypeError) as exc:
        raise HttpError(502, "The echo endpoint returned an unexpected response") from exc
