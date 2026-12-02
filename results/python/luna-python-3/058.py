import sqlite3
from runtime import db_path


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "DELETE FROM purchase_orders WHERE status = ?",
            ("cancelled",),
        )
        rows_changed = cursor.rowcount
    return {"rows_changed": rows_changed}
