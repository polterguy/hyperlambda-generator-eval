import requests
from runtime import HttpError


def handle(args, request, response):
    item_id = args.get("id")
    if isinstance(item_id, bool) or not isinstance(item_id, int):
        raise HttpError(400, "id must be an integer")

    result = requests.delete(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        params={"id": item_id},
    )

    if result.status_code == 200:
        return {"found": True}
    if result.status_code == 404:
        return {"found": False}
    raise HttpError(result.status_code, "Unexpected response from endpoint")
