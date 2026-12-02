from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    try:
        with sqlite3.connect(db_path("generator_eval")) as conn:
            rows = conn.execute(
                """
                SELECT supplier_id, name
                FROM suppliers
                WHERE country = ?
                ORDER BY supplier_id ASC
                """,
                ("France",),
            ).fetchall()
        return [{"supplier_id": row[0], "name": row[1]} for row in rows]
    except sqlite3.Error:
        raise HttpError(500, "Unable to query suppliers")
