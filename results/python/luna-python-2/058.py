from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    import sqlite3

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "DELETE FROM purchase_orders WHERE status = ?",
            ("cancelled",),
        )
        rows_changed = cursor.rowcount

    return {"rows_changed": rows_changed}
