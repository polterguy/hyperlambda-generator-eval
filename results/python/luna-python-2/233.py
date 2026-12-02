import requests
from runtime import HttpError


def handle(args, request, response):
    for key in ("token", "name"):
        if key not in args or not isinstance(args[key], str):
            raise HttpError(400, f"'{key}' must be a string")

    result = requests.put(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
        "generator-eval/fixtures/echo",
        json={"name": args["name"]},
        headers={"Authorization": f"Bearer {args['token']}"},
    )
    result.raise_for_status()
    return result.json()["authorization"]
