import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    supplier = args.get("supplier")
    if supplier is None or isinstance(supplier, bool) or not isinstance(supplier, int):
        raise HttpError(400, "argument 'supplier' is required and must be an int")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            cur = conn.execute(
                "DELETE FROM purchase_orders WHERE supplier_id = ?",
                (supplier,),
            )
            orders = cur.rowcount
            cur = conn.execute(
                "DELETE FROM suppliers WHERE supplier_id = ?",
                (supplier,),
            )
            suppliers = cur.rowcount
    finally:
        conn.close()

    return {"orders": orders, "suppliers": suppliers}
