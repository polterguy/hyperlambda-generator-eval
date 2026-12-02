import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    items = args.get("items")
    if items is None:
        raise HttpError(400, "Missing mandatory argument 'items'")
    if not isinstance(items, list):
        raise HttpError(400, "Argument 'items' must be a list")

    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise HttpError(400, f"items[{index}] must be an object")
        if not isinstance(item.get("product"), str):
            raise HttpError(400, f"items[{index}].product must be a string")
        if not isinstance(item.get("warehouse"), str):
            raise HttpError(400, f"items[{index}].warehouse must be a string")
        qty = item.get("qty")
        if isinstance(qty, bool) or not isinstance(qty, int):
            raise HttpError(400, f"items[{index}].qty must be an integer")

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        # The 'with' block commits only after every insert succeeds;
        # any exception triggers a rollback, leaving the table unchanged.
        with connection:
            connection.executemany(
                "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                [(item["product"], item["warehouse"], item["qty"]) for item in items],
            )
    except sqlite3.Error as exc:
        raise HttpError(400, f"Failed to insert items: {exc}")
    finally:
        connection.close()

    return len(items)
