import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    status = args.get("status")
    if not isinstance(status, str):
        raise HttpError(400, "status must be a string")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        orders, total = conn.execute(
            "SELECT COUNT(*), SUM(total) FROM purchase_orders WHERE status = ?",
            (status,),
        ).fetchone()

    return {"orders": orders, "sum": total}
