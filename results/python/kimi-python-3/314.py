import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    items = args.get("items")
    if items is None:
        raise HttpError(400, "missing mandatory argument: items")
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

    rows = [(item["product"], item["warehouse"], item["qty"]) for item in items]

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            conn.executemany(
                "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                rows,
            )
    finally:
        conn.close()

    log("info", "inserted stock level rows", count=len(rows))
    return len(rows)
