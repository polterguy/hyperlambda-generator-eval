import math
from decimal import Decimal

import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "name" not in args or not isinstance(args["name"], str):
        raise HttpError(400, '"name" must be a string')

    price = args.get("price")
    if isinstance(price, bool) or not isinstance(price, (int, float, Decimal)):
        raise HttpError(400, '"price" must be a decimal number')
    if isinstance(price, float) and not math.isfinite(price):
        raise HttpError(400, '"price" must be a finite decimal number')

    payload = {
        "name": args["name"],
        "price": float(price) if isinstance(price, Decimal) else price,
    }

    result = requests.put(
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
        json=payload,
        timeout=30,
    )
    result.raise_for_status()

    body = result.json()["body"]
    return {"name": body["name"], "price": body["price"]}
