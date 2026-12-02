import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    warehouse = args.get("warehouse")
    qty = args.get("qty")

    if not isinstance(product, str):
        raise HttpError(400, "argument 'product' must be a string")
    if not isinstance(warehouse, str):
        raise HttpError(400, "argument 'warehouse' must be a string")
    if not isinstance(qty, int) or isinstance(qty, bool):
        raise HttpError(400, "argument 'qty' must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
            (qty, product, warehouse),
        )
        if cur.rowcount:
            created = False
        else:
            conn.execute(
                "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                (product, warehouse, qty),
            )
            created = True
        conn.commit()
    finally:
        conn.close()

    return {"created": created}
