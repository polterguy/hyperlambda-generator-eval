import requests

from runtime import HttpError


ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    token = args.get("token")
    name = args.get("name")

    if not isinstance(token, str) or not token or any(
        not 33 <= ord(char) <= 126 for char in token
    ):
        raise HttpError(400, "token must be a nonempty string with no whitespace or control characters")
    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")

    try:
        with requests.Session() as session:
            session.trust_env = False
            result = session.put(
                ECHO_URL,
                json={"name": name},
                headers={"Authorization": f"Bearer {token}"},
                timeout=10,
                allow_redirects=False,
            )
            if not 200 <= result.status_code < 300:
                raise HttpError(502, "Echo endpoint returned an unsuccessful status")
            echoed = result.json()
    except (requests.RequestException, ValueError):
        raise HttpError(502, "Could not read a response from the echo endpoint") from None

    if not isinstance(echoed, dict) or not isinstance(echoed.get("authorization"), str):
        raise HttpError(502, "Echo response did not include the Authorization header")

    return {"authorization": echoed["authorization"]}
