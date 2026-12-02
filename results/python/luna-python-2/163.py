import json

from runtime import HttpError, path


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json"), "r", encoding="utf-8") as f:
            products = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise HttpError(500, "Unable to read products file") from exc

    return [product["name"] for product in products]
