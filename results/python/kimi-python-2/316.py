import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    from_wh = args.get("from")
    to_wh = args.get("to")
    qty = args.get("qty")

    if not isinstance(product, str):
        raise HttpError(400, "Missing or invalid 'product'")
    if not isinstance(from_wh, str):
        raise HttpError(400, "Missing or invalid 'from'")
    if not isinstance(to_wh, str):
        raise HttpError(400, "Missing or invalid 'to'")
    if not isinstance(qty, int) or isinstance(qty, bool):
        raise HttpError(400, "Missing or invalid 'qty'")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            cur = conn.cursor()

            # Subtract from the source warehouse only if enough stock exists.
            cur.execute(
                "UPDATE stock_levels SET qty = qty - ? "
                "WHERE product = ? AND warehouse = ? AND qty >= ?",
                (qty, product, from_wh, qty),
            )
            if cur.rowcount == 0:
                raise HttpError(400, "Not enough stock")

            new_from = cur.execute(
                "SELECT qty FROM stock_levels WHERE product = ? AND warehouse = ?",
                (product, from_wh),
            ).fetchone()[0]

            # Add to the destination warehouse.
            cur.execute(
                "UPDATE stock_levels SET qty = qty + ? "
                "WHERE product = ? AND warehouse = ?",
                (qty, product, to_wh),
            )
            if cur.rowcount == 0:
                cur.execute(
                    "INSERT INTO stock_levels (product, warehouse, qty) "
                    "VALUES (?, ?, ?)",
                    (product, to_wh, qty),
                )

            new_to = cur.execute(
                "SELECT qty FROM stock_levels WHERE product = ? AND warehouse = ?",
                (product, to_wh),
            ).fetchone()[0]
    finally:
        conn.close()

    return {from_wh: new_from, to_wh: new_to}
