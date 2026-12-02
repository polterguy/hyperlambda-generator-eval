import json

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise HttpError(500, "Could not read products file")
    return [p["name"] for p in products]
