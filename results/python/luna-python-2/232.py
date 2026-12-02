import requests
from runtime import HttpError


def handle(args, request, response):
    value = args.get("id")
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, "id must be an integer")

    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
    try:
        result = requests.delete(url, params={"id": value}, timeout=30)
        result.raise_for_status()
        echoed = result.json()
        return {
            "verb": echoed["verb"],
            "body": {"id": echoed["body"]["id"]},
        }
    except requests.RequestException as exc:
        raise HttpError(502, f"Echo endpoint request failed: {exc}")
    except (ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, f"Invalid response from echo endpoint: {exc}")
