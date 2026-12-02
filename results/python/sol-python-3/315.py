import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    for name in ("product", "warehouse"):
        if not isinstance(args.get(name), str):
            raise HttpError(400, f"{name} must be a string")

    qty = args.get("qty")
    if type(qty) is not int or not -(2**63) <= qty < 2**63:
        raise HttpError(400, "qty must be a signed 64-bit integer")

    product = args["product"]
    warehouse = args["warehouse"]

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            conn.execute("BEGIN IMMEDIATE")
            existing = conn.execute(
                "SELECT 1 FROM stock_levels WHERE product = ? AND warehouse = ? LIMIT 1",
                (product, warehouse),
            ).fetchone()
            created = existing is None
            if created:
                conn.execute(
                    "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                    (product, warehouse, qty),
                )
            else:
                conn.execute(
                    "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
                    (qty, product, warehouse),
                )

    return {"created": created}
