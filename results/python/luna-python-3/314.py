from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    if "items" not in args:
        raise HttpError(400, "Missing required argument: items")

    items = args["items"]
    if not isinstance(items, list):
        raise HttpError(400, "items must be a list")

    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise HttpError(400, f"items[{index}] must be an object")
        if not isinstance(item.get("product"), str):
            raise HttpError(400, f"items[{index}].product must be a string")
        if not isinstance(item.get("warehouse"), str):
            raise HttpError(400, f"items[{index}].warehouse must be a string")
        qty = item.get("qty")
        if not isinstance(qty, int) or isinstance(qty, bool):
            raise HttpError(400, f"items[{index}].qty must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        for item in items:
            conn.execute(
                "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                (item["product"], item["warehouse"], item["qty"]),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return len(items)
