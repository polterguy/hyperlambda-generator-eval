import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    status = args.get("status")
    if not isinstance(status, str):
        raise HttpError(400, "status is required and must be a string")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        orders, total = connection.execute(
            """
            SELECT COUNT(*), COALESCE(SUM(total), 0)
            FROM purchase_orders
            WHERE status = ?
            """,
            (status,),
        ).fetchone()

    return {"orders": orders, "sum": total}
