import requests
from runtime import HttpError


def handle(args, request, response):
    for key in ("name", "city"):
        if key not in args or not isinstance(args[key], str):
            raise HttpError(400, f"'{key}' is required and must be a string")

    try:
        result = requests.post(
            "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
            data={"name": args["name"], "city": args["city"]},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=30,
        )
        result.raise_for_status()
        echoed = result.json()["body"]
        return {"name": echoed["name"], "city": echoed["city"]}
    except requests.RequestException:
        raise HttpError(502, "Echo endpoint request failed")
    except (ValueError, KeyError, TypeError):
        raise HttpError(502, "Echo endpoint returned an invalid response")
