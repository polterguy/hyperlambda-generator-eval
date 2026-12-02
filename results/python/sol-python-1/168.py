import json

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"),
        encoding="utf-8",
    ) as file:
        products = json.load(file)

    return {"total_stock": sum(product["stock"] for product in products)}
