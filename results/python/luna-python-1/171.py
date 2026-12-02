import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"), encoding="utf-8") as f:
        products = json.load(f)

    if not isinstance(products, list) or not products:
        raise HttpError(500, "Products file must contain a non-empty array")

    product = max(products, key=lambda item: item["price"])
    return {"name": product["name"], "price": product["price"]}
