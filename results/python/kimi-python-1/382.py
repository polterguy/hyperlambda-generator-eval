import requests
from runtime import HttpError


def handle(args, request, response):
    if "id" not in args:
        raise HttpError(400, "Missing mandatory argument 'id'")

    id_value = args["id"]
    if isinstance(id_value, bool) or not isinstance(id_value, int):
        raise HttpError(400, "Argument 'id' must be an integer")

    resp = requests.get(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        params={"id": id_value},
    )

    if 200 <= resp.status_code <= 299:
        return {"found": True}

    return {"found": False, "status": resp.status_code}
