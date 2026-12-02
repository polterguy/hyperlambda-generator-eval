import json

from runtime import HttpError, path


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"), "r", encoding="utf-8") as f:
            products = json.load(f)
        total_stock = sum(product["stock"] for product in products)
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise HttpError(500, "Unable to read product stock data") from exc

    return {"total_stock": total_stock}
