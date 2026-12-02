import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    status = args.get("status")
    if status is None:
        raise HttpError(400, "missing mandatory argument: status")
    if not isinstance(status, str):
        raise HttpError(400, "argument 'status' must be a string")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(total), 0) "
            "FROM purchase_orders WHERE status = ?",
            (status,),
        ).fetchone()
    finally:
        conn.close()

    return {"orders": row[0], "sum": row[1]}
