import requests

from runtime import HttpError


def handle(args, request, response):
    value = args.get("id")
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, "id must be a long integer")
    if not -(2**63) <= value < 2**63:
        raise HttpError(400, "id must be a long integer")

    url = (
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
        "generator-eval/fixtures/echo"
    )
    try:
        result = requests.delete(url, params={"id": value}, timeout=30)
        result.raise_for_status()
        echoed = result.json()
    except requests.RequestException as exc:
        raise HttpError(502, "The echo endpoint request failed") from exc
    except ValueError as exc:
        raise HttpError(502, "The echo endpoint returned invalid JSON") from exc

    return {
        "verb": echoed["verb"],
        "body": {"id": echoed["body"]["id"]},
    }
