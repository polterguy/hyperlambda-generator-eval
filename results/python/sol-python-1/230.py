import math

import requests
from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    if not isinstance(args.get("name"), str):
        raise HttpError(400, "name is required and must be a string")

    price = args.get("price")
    if type(price) not in (int, float) or (
        isinstance(price, float) and not math.isfinite(price)
    ):
        raise HttpError(400, "price is required and must be a finite JSON number")

    try:
        upstream = requests.put(
            ECHO_URL,
            json={"name": args["name"], "price": price},
            timeout=10,
            allow_redirects=False,
        )
        if not 200 <= upstream.status_code < 300:
            raise HttpError(502, "The echo endpoint returned an unsuccessful status")
        body = upstream.json()["body"]
        return {"name": body["name"], "price": body["price"]}
    except requests.Timeout as exc:
        raise HttpError(504, "The echo endpoint timed out") from exc
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "Could not read a valid response from the echo endpoint") from exc
