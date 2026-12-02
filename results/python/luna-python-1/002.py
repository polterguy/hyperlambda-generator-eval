from runtime import db_path
import sqlite3


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT po_id, status, total
            FROM purchase_orders
            WHERE status = ?
            ORDER BY po_id ASC
            """,
            ("received",),
        ).fetchall()
        return [dict(row) for row in rows]
