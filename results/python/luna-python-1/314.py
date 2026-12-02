import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "items" not in args or not isinstance(args["items"], list):
        raise HttpError(400, "items must be a list")

    items = args["items"]
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            raise HttpError(400, f"items[{i}] must be an object")
        if not isinstance(item.get("product"), str):
            raise HttpError(400, f"items[{i}].product must be a string")
        if not isinstance(item.get("warehouse"), str):
            raise HttpError(400, f"items[{i}].warehouse must be a string")
        if not isinstance(item.get("qty"), int) or isinstance(item.get("qty"), bool):
            raise HttpError(400, f"items[{i}].qty must be an integer")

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
        if conn.in_transaction:
            conn.rollback()
        raise
    finally:
        conn.close()

    return len(items)
