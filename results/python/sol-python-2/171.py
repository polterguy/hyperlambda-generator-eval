import json

from runtime import HttpError, path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"),
        encoding="utf-8",
    ) as file:
        products = json.load(file)

    product = max(products, key=lambda item: item["price"], default=None)
    if product is None:
        raise HttpError(404, "No products found.")
    return {"name": product["name"], "price": product["price"]}
