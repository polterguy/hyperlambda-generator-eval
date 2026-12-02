import requests
from runtime import HttpError


def handle(args, request, response):
    if "id" not in args or isinstance(args["id"], bool) or not isinstance(args["id"], int):
        raise HttpError(400, "id must be an integer")

    result = requests.delete(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        params={"id": args["id"]},
    )

    if result.status_code == 200:
        return {"found": True}
    if result.status_code == 404:
        return {"found": False}
    raise HttpError(result.status_code, "Unexpected response from endpoint")
