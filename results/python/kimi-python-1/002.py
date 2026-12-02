import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT po_id, status, total FROM purchase_orders "
            "WHERE status = ? ORDER BY po_id ASC",
            ("received",),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [
        {"po_id": row[0], "status": row[1], "total": row[2]}
        for row in rows
    ]
