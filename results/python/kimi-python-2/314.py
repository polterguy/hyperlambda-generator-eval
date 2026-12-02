import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    items = args.get("items")
    if items is None:
        raise HttpError(400, "Missing mandatory argument: items")
    if not isinstance(items, list):
        raise HttpError(400, "items must be a list of objects")

    rows = []
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            raise HttpError(400, f"items[{i}] must be an object")
        product = item.get("product")
        warehouse = item.get("warehouse")
        qty = item.get("qty")
        if not isinstance(product, str):
            raise HttpError(400, f"items[{i}].product must be a string")
        if not isinstance(warehouse, str):
            raise HttpError(400, f"items[{i}].warehouse must be a string")
        if not isinstance(qty, int) or isinstance(qty, bool):
            raise HttpError(400, f"items[{i}].qty must be an integer")
        rows.append((product, warehouse, qty))

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        # The connection context manager commits only if the whole block
        # succeeds; any failing insert triggers a rollback, leaving the
        # table unchanged.
        with conn:
            conn.executemany(
                "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                rows,
            )
    finally:
        conn.close()

    return len(rows)
