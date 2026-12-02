import requests

from runtime import HttpError


def handle(args, request, response):
    item_id = args.get("id")
    if type(item_id) is not int or not -(2**63) <= item_id < 2**63:
        raise HttpError(400, "id is required and must be a signed 64-bit integer")

    try:
        result = requests.delete(
            "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
            params={"id": item_id},
            timeout=10,
            allow_redirects=False,
        )
    except requests.RequestException as exc:
        raise HttpError(502, "Could not reach the echo endpoint") from exc

    if result.status_code == 200:
        return {"found": True}
    if result.status_code == 404:
        return {"found": False}
    raise HttpError(502, f"Unexpected status from the echo endpoint: {result.status_code}")
