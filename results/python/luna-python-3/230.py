import math

import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "name" not in args or not isinstance(args["name"], str):
        raise HttpError(400, "name must be a string")

    price = args.get("price")
    if (
        isinstance(price, bool)
        or not isinstance(price, (int, float))
        or not math.isfinite(price)
    ):
        raise HttpError(400, "price must be a finite decimal")

    url = (
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
        "generator-eval/fixtures/echo"
    )
    try:
        result = requests.put(
            url,
            json={"name": args["name"], "price": price},
            timeout=30,
        )
        result.raise_for_status()
        body = result.json()["body"]
        return {"name": body["name"], "price": body["price"]}
    except requests.RequestException as exc:
        raise HttpError(502, "Echo endpoint request failed") from exc
    except (ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "Echo endpoint returned an invalid response") from exc
