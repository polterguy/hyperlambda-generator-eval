import requests
from runtime import HttpError


def handle(args, request, response):
    url = (
        "http://localhost:5000/magic/modules/"
        "fine-tune-hyperlambda/generator-eval/fixtures/echo"
    )
    try:
        with requests.Session() as session:
            session.trust_env = False
            result = session.post(
                url,
                headers={"X-Echo": "trace-42", "Content-Type": "application/json"},
                params={"page": 2},
                json={"a": 1},
                timeout=10,
                allow_redirects=False,
            )
            if not 200 <= result.status_code < 300:
                raise HttpError(502, "The echo endpoint returned an unsuccessful status.")
            data = result.json()
            return {
                "echo": data["x-echo"],
                "page": data["body"]["page"],
                "a": data["body"]["a"],
            }
    except requests.exceptions.Timeout:
        raise HttpError(504, "The echo endpoint timed out.") from None
    except (requests.exceptions.RequestException, ValueError, KeyError, TypeError):
        raise HttpError(502, "Could not obtain a valid response from the echo endpoint.") from None
