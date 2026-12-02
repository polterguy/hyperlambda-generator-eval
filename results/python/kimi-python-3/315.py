import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    product = args.get("product")
    warehouse = args.get("warehouse")
    qty = args.get("qty")

    if not isinstance(product, str) or not product:
        raise HttpError(400, "argument 'product' is required and must be a string")
    if not isinstance(warehouse, str) or not warehouse:
        raise HttpError(400, "argument 'warehouse' is required and must be a string")
    if not isinstance(qty, int) or isinstance(qty, bool):
        raise HttpError(400, "argument 'qty' is required and must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            row = conn.execute(
                "SELECT 1 FROM stock_levels WHERE product = ? AND warehouse = ?",
                (product, warehouse),
            ).fetchone()

            if row is not None:
                conn.execute(
                    "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
                    (qty, product, warehouse),
                )
                created = False
            else:
                conn.execute(
                    "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                    (product, warehouse, qty),
                )
                created = True
    finally:
        conn.close()

    log("info", "stock level upserted", product=product, warehouse=warehouse,
        qty=qty, created=created)

    return {"created": created}
