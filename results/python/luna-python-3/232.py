import requests
from runtime import HttpError

URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    value = args.get("id")
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, "id must be an integer")

    if not -(2**63) <= value < 2**63:
        raise HttpError(400, "id must be a signed 64-bit integer")

    result = requests.delete(URL, params={"id": value}).json()
    return {"verb": result["verb"], "body": {"id": result["body"]["id"]}}
