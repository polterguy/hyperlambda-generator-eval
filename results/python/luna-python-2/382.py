from runtime import HttpError
import requests


def handle(args, request, response):
    if "id" not in args or isinstance(args["id"], bool) or not isinstance(args["id"], int):
        raise HttpError(400, "id must be an integer")

    result = requests.get(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        params={"id": args["id"]},
    )
    if 200 <= result.status_code < 300:
        return {"found": True}
    return {"found": False, "status": result.status_code}
