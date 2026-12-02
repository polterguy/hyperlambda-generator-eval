import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    status = args.get("status")
    if not isinstance(status, str):
        raise HttpError(400, "Missing or invalid status")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            """
            SELECT COUNT(*) AS orders, COALESCE(SUM(total), 0) AS total_sum
            FROM purchase_orders
            WHERE status = ?
            """,
            (status,),
        ).fetchone()
        return {"orders": row[0], "sum": row[1]}
    finally:
        conn.close()
