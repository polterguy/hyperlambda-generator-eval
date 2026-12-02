import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    warehouse = args.get("warehouse")

    if not isinstance(product, str) or not product:
        raise HttpError(400, "mandatory argument 'product' must be a non-empty string")
    if not isinstance(warehouse, str) or not warehouse:
        raise HttpError(400, "mandatory argument 'warehouse' must be a non-empty string")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "DELETE FROM stock_levels WHERE product = ? AND warehouse = ?",
            (product, warehouse),
        )
        conn.commit()
        affected = cursor.rowcount
    finally:
        conn.close()

    return {"affected": affected}
