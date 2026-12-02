import sqlite3
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "SELECT po_id, status, total FROM purchase_orders "
            "WHERE status = ? ORDER BY po_id ASC",
            ("received",),
        )
        rows = [
            {"po_id": po_id, "status": status, "total": total}
            for po_id, status, total in cur.fetchall()
        ]
    finally:
        conn.close()
    return rows
