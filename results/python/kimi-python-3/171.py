import json

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except FileNotFoundError:
        raise HttpError(404, "products.json not found")
    except json.JSONDecodeError:
        raise HttpError(500, "products.json is not valid JSON")

    if not isinstance(products, list) or not products:
        raise HttpError(404, "no products found")

    try:
        top = max(products, key=lambda p: p["price"])
        return {"name": top["name"], "price": top["price"]}
    except (KeyError, TypeError):
        raise HttpError(500, "products have an unexpected structure")
