import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT po_id, status, total
            FROM purchase_orders
            WHERE status = ?
            ORDER BY po_id ASC
            """,
            ("received",),
        )
        return [dict(row) for row in rows]
