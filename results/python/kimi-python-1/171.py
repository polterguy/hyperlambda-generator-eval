import json

from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")

    try:
        with open(real_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except FileNotFoundError:
        raise HttpError(404, "products.json not found")
    except json.JSONDecodeError as e:
        raise HttpError(400, f"Invalid JSON in products.json: {e}")

    if not isinstance(products, list) or not products:
        raise HttpError(400, "products.json must contain a non-empty array of products")

    try:
        best = max(products, key=lambda p: p["price"])
        return {"name": best["name"], "price": best["price"]}
    except (KeyError, TypeError) as e:
        raise HttpError(400, f"Malformed product entry: {e}")
