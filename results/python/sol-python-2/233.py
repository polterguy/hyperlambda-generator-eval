import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/"
    "fine-tune-hyperlambda/generator-eval/fixtures/echo"
)


def handle(args, request, response):
    for key in ("token", "name"):
        if not isinstance(args.get(key), str):
            raise HttpError(400, f"{key} is required and must be a string.")

    token = args["token"]
    if not token or any(not 33 <= ord(char) <= 126 for char in token):
        raise HttpError(400, "token must be a nonempty bearer token without whitespace.")

    try:
        with requests.Session() as session:
            session.trust_env = False
            echo = session.put(
                ECHO_URL,
                json={"name": args["name"]},
                headers={"Authorization": f"Bearer {token}"},
                timeout=10,
                allow_redirects=False,
            )
            if not 200 <= echo.status_code < 300:
                raise HttpError(502, "The echo endpoint returned an unsuccessful status.")
            payload = echo.json()
    except requests.Timeout:
        raise HttpError(504, "The echo endpoint timed out.") from None
    except requests.RequestException:
        raise HttpError(502, "The echo endpoint did not return a valid response.") from None

    if not isinstance(payload, dict) or not isinstance(payload.get("authorization"), str):
        raise HttpError(502, "The echo endpoint did not return an authorization header.")

    return {"authorization": payload["authorization"]}
