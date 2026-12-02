import json

from runtime import HttpError, path, virtual, db_path, log


PRODUCTS_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"


def handle(args, request, response):
    real_path = path(PRODUCTS_FILE)

    try:
        with open(real_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except FileNotFoundError:
        log("error", "products file not found", file=PRODUCTS_FILE)
        raise HttpError(404, "Products file not found")
    except json.JSONDecodeError as e:
        log("error", "products file contains invalid JSON", file=PRODUCTS_FILE, error=str(e))
        raise HttpError(500, "Products file contains invalid JSON")

    if not isinstance(products, list):
        raise HttpError(500, "Products file must contain a JSON array")

    result = []
    for product in products:
        if not isinstance(product, dict):
            continue
        price = product.get("price")
        if isinstance(price, (int, float)) and price > 100:
            result.append({"name": product.get("name"), "price": price})

    return result
