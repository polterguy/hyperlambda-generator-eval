import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    warehouse = args.get("warehouse")

    if product is None or not isinstance(product, str):
        raise HttpError(400, 'Missing or invalid mandatory argument: "product"')
    if warehouse is None or not isinstance(warehouse, str):
        raise HttpError(400, 'Missing or invalid mandatory argument: "warehouse"')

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
