import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except FileNotFoundError:
        raise HttpError(404, "products.json not found")
    except json.JSONDecodeError:
        raise HttpError(500, "products.json is not valid JSON")

    if not isinstance(products, list):
        raise HttpError(500, "products.json must contain a JSON array")

    result = [
        {"name": p["name"], "price": p["price"]}
        for p in products
        if isinstance(p, dict) and p.get("price") is not None and p["price"] > 100
    ]

    return result
