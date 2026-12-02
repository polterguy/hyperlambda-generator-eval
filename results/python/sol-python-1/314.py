import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    items = args.get("items")
    if not isinstance(items, list):
        raise HttpError(400, "items must be a list")

    rows = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise HttpError(400, f"items[{index}] must be an object")

        product = item.get("product")
        warehouse = item.get("warehouse")
        qty = item.get("qty")
        if not isinstance(product, str) or not isinstance(warehouse, str):
            raise HttpError(400, f"items[{index}] must have string product and warehouse fields")
        if type(qty) is not int or not (-(2**63) <= qty < 2**63):
            raise HttpError(400, f"items[{index}].qty must be a signed 64-bit integer")

        rows.append((product, warehouse, qty))

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            conn.execute("BEGIN")
            cursor = conn.executemany(
                "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                rows,
            )
            if cursor.rowcount != len(rows):
                raise HttpError(409, "Not all items could be inserted")
            inserted = cursor.rowcount

    return inserted
