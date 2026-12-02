import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    warehouse = args.get("warehouse")

    if not isinstance(product, str):
        raise HttpError(400, "product is required and must be a string")
    if not isinstance(warehouse, str):
        raise HttpError(400, "warehouse is required and must be a string")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            cursor = connection.execute(
                "DELETE FROM stock_levels WHERE product = ? AND warehouse = ?",
                (product, warehouse),
            )
            affected = cursor.rowcount

    return {"affected": affected}
