import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")
    try:
        with open(real_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except FileNotFoundError:
        raise HttpError(404, "products.json not found")
    except json.JSONDecodeError:
        raise HttpError(500, "products.json contains invalid JSON")

    return [product["name"] for product in products]
