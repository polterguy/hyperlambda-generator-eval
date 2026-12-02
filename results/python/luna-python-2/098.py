from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT supplier_id, name
            FROM suppliers
            WHERE country = ?
            ORDER BY supplier_id ASC
            """,
            ("France",),
        ).fetchall()
        return [dict(row) for row in rows]
