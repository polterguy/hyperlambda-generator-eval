import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            products = json.load(file)
    except FileNotFoundError:
        raise HttpError(404, "Products file not found")

    if not isinstance(products, list):
        raise HttpError(500, "Products file must contain an array")

    return [product["name"] for product in products]
