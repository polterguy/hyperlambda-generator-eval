import json

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        raise HttpError(400, f"Unable to read products file: {e}")

    if not isinstance(products, list) or not products:
        raise HttpError(400, "Products file must contain a non-empty array")

    try:
        top = max(products, key=lambda p: p["price"])
        return {"name": top["name"], "price": top["price"]}
    except (KeyError, TypeError) as e:
        raise HttpError(400, f"Invalid product entry: {e}")
