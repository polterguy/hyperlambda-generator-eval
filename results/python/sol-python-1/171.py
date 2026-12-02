import json

from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"), encoding="utf-8") as file:
        products = json.load(file)

    product = max(products, key=lambda item: item["price"], default=None)
    if product is None:
        return None
    return {"name": product["name"], "price": product["price"]}
