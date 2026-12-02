from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    product = args.get("product")
    warehouse = args.get("warehouse")
    qty = args.get("qty")

    if not isinstance(product, str):
        raise HttpError(400, "product must be a string")
    if not isinstance(warehouse, str):
        raise HttpError(400, "warehouse must be a string")
    if isinstance(qty, bool) or not isinstance(qty, int):
        raise HttpError(400, "qty must be an integer")

    conn = __import__("sqlite3").connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        row = conn.execute(
            "SELECT 1 FROM stock_levels WHERE product = ? AND warehouse = ? LIMIT 1",
            (product, warehouse),
        ).fetchone()

        if row:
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

        conn.commit()
        return {"created": created}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
