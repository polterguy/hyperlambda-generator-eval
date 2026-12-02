import json

from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"), encoding="utf-8") as f:
        products = json.load(f)

    product = max(products, key=lambda item: item["price"])
    return {"name": product["name"], "price": product["price"]}
