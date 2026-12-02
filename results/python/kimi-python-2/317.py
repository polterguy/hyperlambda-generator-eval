import sqlite3

from runtime import HttpError, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict) or "supplier" not in args:
        raise HttpError(400, "Missing mandatory argument: supplier")

    supplier = args["supplier"]
    if isinstance(supplier, bool):
        raise HttpError(400, "Argument 'supplier' must be an integer")
    if isinstance(supplier, str):
        text = supplier.strip()
        if text.lstrip("+-").isdigit():
            supplier = int(text)
        else:
            raise HttpError(400, "Argument 'supplier' must be an integer")
    if not isinstance(supplier, int):
        raise HttpError(400, "Argument 'supplier' must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:  # single transaction: commit on success, rollback on error
            orders_cursor = conn.execute(
                "DELETE FROM purchase_orders WHERE supplier_id = ?", (supplier,)
            )
            orders_deleted = orders_cursor.rowcount

            suppliers_cursor = conn.execute(
                "DELETE FROM suppliers WHERE supplier_id = ?", (supplier,)
            )
            suppliers_deleted = suppliers_cursor.rowcount
    except sqlite3.Error as exc:
        log("error", "Failed to delete supplier", supplier=supplier, error=str(exc))
        raise
    finally:
        conn.close()

    log(
        "info",
        "Deleted supplier and purchase orders",
        supplier=supplier,
        orders=orders_deleted,
        suppliers=suppliers_deleted,
    )

    return {"orders": orders_deleted, "suppliers": suppliers_deleted}
