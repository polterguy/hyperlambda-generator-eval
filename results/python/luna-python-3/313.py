import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "status" not in args or not isinstance(args["status"], str):
        raise HttpError(400, "A string status is required.")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            """
            SELECT COUNT(*), COALESCE(SUM(total), 0)
            FROM purchase_orders
            WHERE status = ?
            """,
            (args["status"],),
        ).fetchone()

    return {"orders": row[0], "sum": row[1]}
