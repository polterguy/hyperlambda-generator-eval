import json

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except FileNotFoundError:
        raise HttpError(404, "products.json not found")
    except json.JSONDecodeError as exc:
        raise HttpError(400, f"Invalid JSON in products.json: {exc}")

    if not isinstance(products, list):
        raise HttpError(400, "products.json must contain a JSON array")

    total_stock = sum(int(p.get("stock", 0)) for p in products)

    return {"total_stock": total_stock}
