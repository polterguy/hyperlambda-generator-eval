import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")
    with open(file_path, "r", encoding="utf-8") as file:
        products = json.load(file)

    if not products:
        raise HttpError(404, "No products found")

    product = max(products, key=lambda item: item["price"])
    return {"name": product["name"], "price": product["price"]}
