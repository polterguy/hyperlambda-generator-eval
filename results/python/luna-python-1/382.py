import requests

from runtime import HttpError


def handle(args, request, response):
    value = args.get("id")
    if type(value) is not int:
        raise HttpError(400, "Missing or invalid required argument: id")

    result = requests.get(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        params={"id": value},
    )

    if 200 <= result.status_code < 300:
        return {"found": True}

    return {"found": False, "status": result.status_code}
