import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier = args.get("supplier")
    if type(supplier) is not int:
        raise HttpError(400, "supplier must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            orders_deleted = conn.execute(
                "DELETE FROM purchase_orders WHERE supplier_id = ?",
                (supplier,),
            ).rowcount
            suppliers_deleted = conn.execute(
                "DELETE FROM suppliers WHERE supplier_id = ?",
                (supplier,),
            ).rowcount
        return {
            "orders": orders_deleted,
            "suppliers": suppliers_deleted,
        }
    finally:
        conn.close()
