import requests

from runtime import HttpError


def handle(args, request, response):
    identifier = args.get("id")
    if type(identifier) is not int:
        raise HttpError(400, "The 'id' argument must be an integer.")

    result = requests.get(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        params={"id": identifier},
        allow_redirects=False,
        timeout=10,
    )

    if 200 <= result.status_code <= 299:
        return {"found": True}
    return {"found": False, "status": result.status_code}
