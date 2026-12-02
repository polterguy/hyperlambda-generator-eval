import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")
    with open(file_path, "r", encoding="utf-8") as f:
        products = json.load(f)

    return [
        {"name": product["name"], "price": product["price"]}
        for product in products
        if product["price"] > 100
    ]
