import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier = args.get("supplier")
    if type(supplier) is not int or not -(2**63) <= supplier < 2**63:
        raise HttpError(400, "supplier must be a 64-bit integer")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            conn.execute("BEGIN")
            orders = conn.execute(
                "DELETE FROM purchase_orders WHERE supplier_id = ?", (supplier,)
            ).rowcount
            suppliers = conn.execute(
                "DELETE FROM suppliers WHERE supplier_id = ?", (supplier,)
            ).rowcount

    return {"orders": orders, "suppliers": suppliers}
