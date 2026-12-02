import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    from_wh = args.get("from")
    to_wh = args.get("to")
    qty = args.get("qty")

    if not isinstance(product, str):
        raise HttpError(400, "Missing or invalid argument: product")
    if not isinstance(from_wh, str):
        raise HttpError(400, "Missing or invalid argument: from")
    if not isinstance(to_wh, str):
        raise HttpError(400, "Missing or invalid argument: to")
    if isinstance(qty, bool) or not isinstance(qty, int):
        raise HttpError(400, "Missing or invalid argument: qty")

    con = sqlite3.connect(db_path("generator_eval"), isolation_level=None)
    try:
        con.execute("BEGIN IMMEDIATE")
        result = {}
        try:
            for warehouse, delta in ((from_wh, -qty), (to_wh, qty)):
                row = con.execute(
                    "SELECT qty FROM stock_levels WHERE product = ? AND warehouse = ?",
                    (product, warehouse),
                ).fetchone()
                current = row[0] if row is not None else 0
                new_qty = current + delta
                if new_qty < 0:
                    raise HttpError(400, "Not enough stock")
                if row is not None:
                    con.execute(
                        "UPDATE stock_levels SET qty = ? "
                        "WHERE product = ? AND warehouse = ?",
                        (new_qty, product, warehouse),
                    )
                else:
                    con.execute(
                        "INSERT INTO stock_levels (product, warehouse, qty) "
                        "VALUES (?, ?, ?)",
                        (product, warehouse, new_qty),
                    )
                result[warehouse] = new_qty
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()

    return result
