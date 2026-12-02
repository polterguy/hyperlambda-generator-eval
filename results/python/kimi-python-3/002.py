import sqlite3

from runtime import db_path


def handle(args, request, response):
    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT po_id, status, total
            FROM purchase_orders
            WHERE status = ?
            ORDER BY po_id ASC
            """,
            ("received",),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()
