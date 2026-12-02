import requests

from runtime import HttpError


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
    try:
        result = requests.post(
            url,
            headers={"X-Echo": "trace-42", "Content-Type": "application/json"},
            params={"page": 2},
            json={"a": 1},
            timeout=10,
            allow_redirects=False,
        )
        result.raise_for_status()
        data = result.json()
        return {
            "echo": data["x-echo"],
            "page": data["body"]["page"],
            "a": data["body"]["a"],
        }
    except requests.Timeout as exc:
        raise HttpError(504, "The echo endpoint timed out.") from exc
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "The echo endpoint did not return the expected response.") from exc
