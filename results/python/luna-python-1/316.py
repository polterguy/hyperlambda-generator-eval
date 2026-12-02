import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    for name in ("product", "from", "to"):
        if name not in args or not isinstance(args[name], str):
            raise HttpError(400, f"'{name}' must be a string")

    if "qty" not in args or isinstance(args["qty"], bool) or not isinstance(args["qty"], int):
        raise HttpError(400, "'qty' must be an integer")

    product = args["product"]
    source = args["from"]
    destination = args["to"]
    qty = args["qty"]

    if qty < 0:
        raise HttpError(400, "'qty' must be non-negative")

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
            raise HttpError(404, "Stock row not found")

        source_qty = source_row[0]
        destination_qty = destination_row[0]

        if source_qty - qty < 0:
            raise HttpError(400, "Not enough stock")

        if source != destination:
            source_qty -= qty
            destination_qty += qty
            conn.execute(
                "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
                (source_qty, product, source),
            )
            conn.execute(
                "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
                (destination_qty, product, destination),
            )

        conn.commit()
        return {source: source_qty, destination: destination_qty}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
