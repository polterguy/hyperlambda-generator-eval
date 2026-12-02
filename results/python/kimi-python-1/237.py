import requests

from runtime import HttpError

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str):
        raise HttpError(400, "Missing or invalid mandatory argument 'name'")

    city = args.get("city")
    if not isinstance(city, str):
        raise HttpError(400, "Missing or invalid mandatory argument 'city'")

    result = requests.post(
        ECHO_URL,
        data={"name": name, "city": city},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    result.raise_for_status()

    body = result.json().get("body", {})

    return {
        "name": body.get("name"),
        "city": body.get("city"),
    }
