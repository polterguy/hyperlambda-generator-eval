import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    from_wh = args.get("from")
    to_wh = args.get("to")
    qty = args.get("qty")

    if not isinstance(product, str) or not product:
        raise HttpError(400, "Missing or invalid 'product'")
    if not isinstance(from_wh, str) or not from_wh:
        raise HttpError(400, "Missing or invalid 'from'")
    if not isinstance(to_wh, str) or not to_wh:
        raise HttpError(400, "Missing or invalid 'to'")
    if not isinstance(qty, int) or isinstance(qty, bool):
        raise HttpError(400, "Missing or invalid 'qty'")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            cur = conn.execute(
                "SELECT qty FROM stock_levels WHERE product = ? AND warehouse = ?",
                (product, from_wh),
            )
            row = cur.fetchone()
            current_from = row[0] if row else 0

            new_from = current_from - qty
            if new_from < 0:
                raise HttpError(400, "Not enough stock")

            conn.execute(
                "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
                (new_from, product, from_wh),
            )

            cur = conn.execute(
                "SELECT qty FROM stock_levels WHERE product = ? AND warehouse = ?",
                (product, to_wh),
            )
            row = cur.fetchone()
            if row is not None:
                new_to = row[0] + qty
                conn.execute(
                    "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
                    (new_to, product, to_wh),
                )
            else:
                new_to = qty
                conn.execute(
                    "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                    (product, to_wh, new_to),
                )
    finally:
        conn.close()

    return {from_wh: new_from, to_wh: new_to}
