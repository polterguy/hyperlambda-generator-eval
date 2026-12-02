import json
import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")

    if not os.path.isfile(real_path):
        raise HttpError(404, "products.json not found")

    try:
        with open(real_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except json.JSONDecodeError as e:
        log("error", "Failed to parse products.json", error=str(e))
        raise HttpError(500, "Invalid JSON in products.json")

    if not isinstance(products, list):
        raise HttpError(500, "products.json is not a JSON array")

    return [p["name"] for p in products if isinstance(p, dict) and "name" in p]
