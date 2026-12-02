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
        raise HttpError(400, "products.json contains invalid JSON")

    if not isinstance(products, list):
        raise HttpError(400, "products.json must contain a JSON array")

    return [
        {"name": product["name"], "price": product["price"]}
        for product in products
        if isinstance(product, dict)
        and isinstance(product.get("price"), (int, float))
        and product["price"] > 100
    ]
