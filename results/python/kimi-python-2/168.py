import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except FileNotFoundError:
        raise HttpError(404, "products.json not found")
    except json.JSONDecodeError:
        raise HttpError(400, "products.json is not valid JSON")

    if not isinstance(products, list):
        raise HttpError(400, "products.json must contain an array of objects")

    total_stock = 0
    for item in products:
        if isinstance(item, dict):
            stock = item.get("stock", 0)
            if isinstance(stock, (int, float)) and not isinstance(stock, bool):
                total_stock += stock

    return {"total_stock": total_stock}
