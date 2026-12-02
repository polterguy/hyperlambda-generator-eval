import requests
from runtime import HttpError


def handle(args, request, response):
    identifier = args.get("id")
    if type(identifier) is not int:
        raise HttpError(400, "id is required and must be an integer")

    try:
        result = requests.get(
            "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
            params={"id": identifier},
            allow_redirects=False,
            timeout=10,
        )
    except requests.RequestException as exc:
        raise HttpError(502, "Could not get a response from the echo endpoint") from exc

    if 200 <= result.status_code <= 299:
        return {"found": True}
    return {"found": False, "status": result.status_code}
