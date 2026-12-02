import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    for name, expected_type in (
        ("product", str),
        ("warehouse", str),
        ("qty", int),
    ):
        if name not in args or type(args[name]) is not expected_type:
            raise HttpError(400, f"{name} is required and must be a {expected_type.__name__}")

    product, warehouse, qty = args["product"], args["warehouse"], args["qty"]
    if not -(2**63) <= qty < 2**63:
        raise HttpError(400, "qty must fit in a signed 64-bit integer")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            conn.execute("BEGIN IMMEDIATE")
            updated = conn.execute(
                "UPDATE stock_levels SET qty = ? WHERE product = ? AND warehouse = ?",
                (qty, product, warehouse),
            )
            created = updated.rowcount == 0
            if created:
                conn.execute(
                    "INSERT INTO stock_levels (product, warehouse, qty) VALUES (?, ?, ?)",
                    (product, warehouse, qty),
                )

    return {"created": created}
