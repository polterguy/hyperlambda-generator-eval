from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    product = args.get("product")
    warehouse = args.get("warehouse")

    if not isinstance(product, str):
        raise HttpError(400, "product must be a string")
    if not isinstance(warehouse, str):
        raise HttpError(400, "warehouse must be a string")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "DELETE FROM stock_levels WHERE product = ? AND warehouse = ?",
            (product, warehouse),
        )
        affected = cursor.rowcount

    return {"affected": affected}
