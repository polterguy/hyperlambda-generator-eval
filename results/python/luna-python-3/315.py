from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    warehouse = args.get("warehouse")
    qty = args.get("qty")

    if not isinstance(product, str):
        raise HttpError(400, "product must be a string")
    if not isinstance(warehouse, str):
        raise HttpError(400, "warehouse must be a string")
    if not isinstance(qty, int) or isinstance(qty, bool):
        raise HttpError(400, "qty must be an integer")

    conn = db_path("generator_eval")
    import sqlite3
    connection = sqlite3.connect(conn)
    try:
        connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT 1 FROM stock_levels WHERE product = ? AND warehouse = ?",
            (product, warehouse),
        ).fetchone()

        if row:
            connection.execute(
                "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
                (qty, product, warehouse),
            )
            created = False
        else:
            connection.execute(
                "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                (product, warehouse, qty),
            )
            created = True

        connection.commit()
        return {"created": created}
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
