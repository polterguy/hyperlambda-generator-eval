import json

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"),
        encoding="utf-8",
    ) as file:
        products = json.load(file)

    return [
        {"name": product["name"], "price": product["price"]}
        for product in products
        if product["price"] > 100
    ]
