import requests

from runtime import HttpError


def handle(args, request, response):
    url = (
        "http://localhost:5000/magic/modules/"
        "fine-tune-hyperlambda/generator-eval/fixtures/echo"
    )
    payload = {"user": {"name": "Ada"}, "roles": ["admin", "developer"]}

    try:
        echo = requests.post(url, json=payload, timeout=10)
        echo.raise_for_status()
        return echo.json()["body"]["roles"][1]
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exc:
        raise HttpError(502, "The echo endpoint did not return the second role.") from exc
