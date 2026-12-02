import json

from runtime import HttpError, path


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"), encoding="utf-8") as file:
            products = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        raise HttpError(500, "Unable to read products data") from exc

    if not isinstance(products, list):
        raise HttpError(500, "Products data must be an array")

    try:
        total_stock = sum(product["stock"] for product in products)
    except (TypeError, KeyError) as exc:
        raise HttpError(500, "Invalid products data") from exc

    return {"total_stock": total_stock}
