import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"), "r", encoding="utf-8") as file:
            products = json.load(file)
    except FileNotFoundError:
        raise HttpError(404, "Products file not found")

    return [
        {"name": product["name"], "price": product["price"]}
        for product in products
        if product["price"] > 100
    ]
