import requests
from runtime import HttpError


def handle(args, request, response):
    if "id" not in args:
        raise HttpError(400, "Missing required argument: id")

    item_id = args["id"]
    if isinstance(item_id, bool) or not isinstance(item_id, int):
        raise HttpError(400, "Argument id must be an integer")
    if not -(2**63) <= item_id < 2**63:
        raise HttpError(400, "Argument id is outside the valid long range")

    result = requests.delete(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        params={"id": item_id},
    )

    if result.status_code == 200:
        return {"found": True}
    if result.status_code == 404:
        return {"found": False}
    raise HttpError(result.status_code, "Unexpected response from endpoint")
