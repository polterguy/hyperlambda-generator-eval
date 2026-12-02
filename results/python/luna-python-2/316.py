from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    for name in ("product", "from", "to"):
        if name not in args or not isinstance(args[name], str):
            raise HttpError(400, f"'{name}' must be a string")

    if "qty" not in args or isinstance(args["qty"], bool) or not isinstance(args["qty"], int):
        raise HttpError(400, "'qty' must be an integer")

    product = args["product"]
    source = args["from"]
    destination = args["to"]
    quantity = args["qty"]

    if quantity < 0:
        raise HttpError(400, "'qty' must not be negative")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN IMMEDIATE")

        source_row = conn.execute(
            "SELECT qty FROM stock_levels WHERE product = ? AND warehouse = ?",
            (product, source),
        ).fetchone()
        destination_row = conn.execute(
            "SELECT qty FROM stock_levels WHERE product = ? AND warehouse = ?",
            (product, destination),
        ).fetchone()

        if source_row is None or destination_row is None:
            raise HttpError(400, "Stock row not found")

        source_qty = source_row[0]
        destination_qty = destination_row[0]

        if source_qty - quantity < 0:
            raise HttpError(400, "Not enough stock")

        if source != destination:
            new_source_qty = source_qty - quantity
            new_destination_qty = destination_qty + quantity

            conn.execute(
                "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
                (new_source_qty, product, source),
            )
            conn.execute(
                "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
                (new_destination_qty, product, destination),
            )
        else:
            new_source_qty = source_qty
            new_destination_qty = source_qty

        conn.commit()
        return {source: new_source_qty, destination: new_destination_qty}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
