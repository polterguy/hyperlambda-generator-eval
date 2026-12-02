import sqlite3

from runtime import HttpError, db_path


def _parse_supplier(args):
    if "supplier" not in args:
        raise HttpError(400, "missing mandatory argument: supplier")
    supplier = args["supplier"]
    if isinstance(supplier, bool):
        raise HttpError(400, "argument 'supplier' must be an int")
    if isinstance(supplier, int):
        return supplier
    if isinstance(supplier, str):
        text = supplier.strip()
        if text.lstrip("-").isdigit() and text not in ("", "-"):
            return int(text)
    raise HttpError(400, "argument 'supplier' must be an int")


def handle(args, request, response):
    supplier_id = _parse_supplier(args)

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        cur = conn.execute(
            "DELETE FROM purchase_orders WHERE supplier_id = ?", (supplier_id,)
        )
        orders_deleted = cur.rowcount
        cur = conn.execute(
            "DELETE FROM suppliers WHERE supplier_id = ?", (supplier_id,)
        )
        suppliers_deleted = cur.rowcount
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return {"orders": orders_deleted, "suppliers": suppliers_deleted}
