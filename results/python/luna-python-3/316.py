from runtime import HttpError, db_path

import sqlite3


def handle(args, request, response):
    for name in ("product", "from", "to"):
        if name not in args or not isinstance(args[name], str):
            raise HttpError(400, f"Invalid or missing argument: {name}")

    if "qty" not in args or isinstance(args["qty"], bool) or not isinstance(args["qty"], int):
        raise HttpError(400, "Invalid or missing argument: qty")

    product = args["product"]
    source = args["from"]
    target = args["to"]
    qty = args["qty"]

    if qty < 0:
        raise HttpError(400, "qty must not be negative")

    conn = sqlite3.connect(db_path("generator_eval"), isolation_level=None)
    try:
        conn.execute("BEGIN IMMEDIATE")

        source_row = conn.execute(
            "SELECT qty FROM stock_levels WHERE product = ? AND warehouse = ?",
            (product, source),
        ).fetchone()
        if source_row is None:
            raise HttpError(400, "Stock row not found")

        source_qty = source_row[0]
        if source_qty < qty:
            raise HttpError(400, "Not enough stock")

        if source == target:
            conn.execute("COMMIT")
            return {source: source_qty}

        target_row = conn.execute(
            "SELECT qty FROM stock_levels WHERE product = ? AND warehouse = ?",
            (product, target),
        ).fetchone()
        if target_row is None:
            raise HttpError(400, "Stock row not found")

        new_source_qty = source_qty - qty
        new_target_qty = target_row[0] + qty

        conn.execute(
            "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
            (new_source_qty, product, source),
        )
        conn.execute(
            "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
            (new_target_qty, product, target),
        )
        conn.execute("COMMIT")

        return {source: new_source_qty, target: new_target_qty}
    except Exception:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()
