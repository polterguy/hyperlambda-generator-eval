import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    if not isinstance(product, str):
        raise HttpError(400, "mandatory argument 'product' must be a string")

    warehouse = args.get("warehouse")
    if not isinstance(warehouse, str):
        raise HttpError(400, "mandatory argument 'warehouse' must be a string")

    qty = args.get("qty")
    if isinstance(qty, bool) or not isinstance(qty, int):
        raise HttpError(400, "mandatory argument 'qty' must be an int")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        # The 'with conn' block runs as a single transaction:
        # it commits on success and rolls back on any exception.
        with conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS stock_levels ("
                "  product TEXT NOT NULL, "
                "  warehouse TEXT NOT NULL, "
                "  qty INTEGER NOT NULL, "
                "  PRIMARY KEY (product, warehouse)"
                ")"
            )
            cur = conn.execute(
                "UPDATE stock_levels SET qty = ? "
                "WHERE product = ? AND warehouse = ?",
                (qty, product, warehouse),
            )
            created = cur.rowcount == 0
            if created:
                conn.execute(
                    "INSERT INTO stock_levels (product, warehouse, qty) "
                    "VALUES (?, ?, ?)",
                    (product, warehouse, qty),
                )
    finally:
        conn.close()

    return {"created": created}
