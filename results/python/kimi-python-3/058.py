import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "DELETE FROM purchase_orders WHERE status = ?",
            ("cancelled",),
        )
        rows_changed = cursor.rowcount
        conn.commit()
    finally:
        conn.close()

    return {"rows_changed": rows_changed}
