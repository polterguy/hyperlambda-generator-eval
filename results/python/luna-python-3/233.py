import requests
from runtime import HttpError


def handle(args, request, response):
    token = args.get("token")
    name = args.get("name")

    if not isinstance(token, str):
        raise HttpError(400, "token must be a string")
    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")

    result = requests.put(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        json={"name": name},
        headers={"Authorization": f"Bearer {token}"},
    )
    result.raise_for_status()
    return result.json().get("authorization")
