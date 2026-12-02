import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/products.json")

    try:
        with open(real_path, "r", encoding="utf-8") as f:
            products = json.load(f)
    except FileNotFoundError:
        raise HttpError(404, "products.json not found")
    except json.JSONDecodeError:
        raise HttpError(500, "products.json contains invalid JSON")

    if not isinstance(products, list):
        raise HttpError(500, "products.json does not contain a JSON array")

    total_stock = 0
    for product in products:
        stock = product.get("stock", 0)
        if isinstance(stock, bool) or not isinstance(stock, (int, float)):
            raise HttpError(500, "Invalid stock value in products.json")
        total_stock += stock

    log("info", "Computed total stock", total_stock=total_stock, count=len(products))

    return {"total_stock": total_stock}
